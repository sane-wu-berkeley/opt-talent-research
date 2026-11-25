#!/usr/bin/env python3
"""Independent recount of the SEVIS post-completion OPT spell flow from the staged IFP files
(calibration_v2/work/sevis/*.parquet), in memory and read-only. Run from the repository root.
Audit result (Nov 25, 2026): annual rows 1,767,843; collision fingerprints 11,284 (both identical to
calibration_v2/sevis_flow.json); distinct fingerprints 639,620; complete unambiguous 490,767;
program end FY2007-14 294,539; final 290,394 -- each 3 below the pipeline because six annual
spell groups have tied modes in a fingerprint field, which DuckDB's mode() resolves arbitrarily."""
import duckdb, sys
db = duckdb.connect(); db.execute("SET threads=4; SET memory_limit='4GB'")
db.execute("create view raw as select * from read_parquet('calibration_v2/work/sevis/*.parquet')")
# One row per annual file x person-id x school x program end x OPT start, post-completion OPT, FY<=2014.
db.execute("""create table a as select fy,pid,school,end_date,a0,
   mode(birth) birth, mode(entry_date) entry_date, mode(begin_date) begin_date, mode(cip) cip
   from raw where fy<=2014 and kind='opt' and opt='post-completion' and a0 is not null group by fy,pid,school,end_date,a0""")
db.execute("""create table f as select *, struct_pack(b:=birth,e:=entry_date,s:=school,c:=cip,g:=begin_date,d:=end_date,o:=a0) k from a""")
db.execute("""create table coll as select k from f group by fy,k having count(*)>1""")
db.execute("""create table u as select * from f where k not in (select k from coll)
   and birth is not null and entry_date is not null and school is not null and cip is not null
   and begin_date is not null and end_date is not null qualify row_number() over(partition by k order by fy desc)=1""")
q = lambda s: db.sql(s).fetchone()[0]
print("annual rows", q("select count(*) from f"))
print("distinct fingerprints", q("select count(distinct k) from f"))
print("collision fingerprints", q("select count(distinct k) from coll"))
print("complete unambiguous", q("select count(*) from u"))
print("program end FY2007-14", q("select count(*) from u where end_date between date '2006-10-01' and date '2014-09-30'"))
print("auth window", q("select count(*) from u where end_date between date '2006-10-01' and date '2014-09-30' and a0-end_date between -90 and 150"))
print("final (auth window) by cohort:", db.sql("select year(end_date+interval 3 months) c,count(*) from u where end_date between date '2006-10-01' and date '2014-09-30' and a0-end_date between -90 and 150 group by c order by c").fetchall())
