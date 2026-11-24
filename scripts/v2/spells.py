"""Construct candidate program and spell links, keeping ambiguous fingerprints out."""

import json
import duckdb
from sources import WORK, OUT


def link_status(db):
    db.execute("""create or replace temp table student_flags as
          select fy,pid,max(a0) filter(where opt='stem') as last_stem,
                 bool_or(status in ('h1b','1b1')) as h1b from raw where fy<=2014 group by fy,pid""")
    db.execute("""create or replace table spells as with admissible as
          (select * from dedup where end_date between date '2006-10-01' and date '2014-09-30'
           and a0-end_date between -90 and 150 and (j1 is null or j1-a0 between -365 and 365)),
          flags as (select a.finger,bool_or(f.last_stem>a.a0) as stem_next,bool_or(f.h1b) as cos
          from assigned a semi join admissible using(finger) join student_flags f using(fy,pid)
          group by a.finger)
          select d.*,year(d.end_date+interval 3 months) cohort,coalesce(f.stem_next,false) stem_next,
          coalesce(f.cos,false) cos from admissible d left join flags f using(finger)""")


def main():
    db = duckdb.connect(str(WORK / "sevis.duckdb"))
    db.execute("SET threads=4; SET memory_limit='4GB'")
    db.execute(
        f"create or replace view raw as select * from read_parquet('{WORK}/sevis/*.parquet')"
    )
    for yr in range(2006, 2023):
        db.execute(f"""create or replace table prog_{yr} as select fy,pid,sid,school,city,state,begin_date,end_date,birth,entry_date,cip,
                  min(citizen) citizen,min(tuition) tuition,min(personal) personal,min(otherfund) otherfund,
                  min(schoolfund) schoolfund,min(campusfund) campusfund,
                  count(distinct (tuition,personal,otherfund)) fund_variants,
                  min(a0) filter(where opt='stem') first_stem, bool_or(status in ('h1b','1b1')) h1b,
                  md5(to_json(row(birth,entry_date,school,cip,begin_date,end_date))) as signature
                  from raw where fy={yr} group by all""")
    db.execute(
        "create or replace view prog as "
        + " union all ".join(f"select * from prog_{yr}" for yr in range(2006, 2023))
    )
    db.execute("""create or replace table sidtest as with t as (select distinct fy,sid,begin_date,school,birth,entry_date
               from prog where hash(sid)%100=0) select a.fy,count(*) same_id_pairs,
               count_if(a.begin_date=b.begin_date and a.school=b.school) matching_program,
               count_if(a.begin_date=b.begin_date and a.school=b.school and a.birth=b.birth and a.entry_date=b.entry_date) matching_fingerprint
               from t a join t b on a.sid=b.sid and a.fy+1=b.fy group by a.fy order by 1""")
    db.table("sidtest").df().to_csv(OUT / "sevis_key_test.csv", index=False)
    db.execute("""create or replace table annual_spells as select fy,pid,school,end_date,a0,
                   mode(citizen) citizen,mode(city) city,mode(state) state,mode(cip) cip,mode(sid) sid,
                   mode(birth) birth,mode(entry_date) entry_date,mode(begin_date) begin_date,
                   max(a1) a1,min(j1) j1,count(distinct employer) n_emp,max(unemp) U
                   from raw where fy<=2014 and kind='opt' and opt='post-completion' and a0 is not null group by all""")
    db.execute("""create or replace table assigned as select *,
        md5(to_json(row(birth,entry_date,school,cip,begin_date,end_date,a0))) finger
        from annual_spells""")
    db.execute("""create or replace table collisions as select distinct finger from
        (select fy,finger from assigned group by all having count(*)>1)""")
    db.execute("""create or replace table dedup as select * from assigned
        where finger not in (select finger from collisions) and birth is not null and entry_date is not null and
        school is not null and cip is not null and begin_date is not null and end_date is not null
        qualify row_number() over(partition by finger order by fy desc)=1""")
    link_status(db)
    counts = {}
    for key, query in {
        "annual_rows": "select count(*) from annual_spells",
        "collision_fingerprints": "select count(*) from collisions",
        "distinct_fingerprints": "select count(distinct finger) from assigned",
        "excluded_annual_collision": "select count(*) from assigned semi join collisions using(finger)",
        "distinct_complete_unambiguous": "select count(*) from dedup",
        "program_end_window": "select count(*) from dedup where end_date between '2006-10-01' and '2014-09-30'",
        "auth_window": "select count(*) from dedup where end_date between '2006-10-01' and '2014-09-30' and a0-end_date between -90 and 150",
        "final_spells": "select count(*) from spells",
    }.items():
        counts[key] = db.sql(query).fetchall()[0][0]
    (OUT / "sevis_flow.json").write_text(json.dumps(counts, indent=2) + "\n")
    db.execute("""create or replace table prog_unique as with valid as (
             select signature from prog where fy>=2010 group by signature,fy having count(distinct pid)>1)
             select * from prog where fy>=2010 and birth is not null and entry_date is not null and
             begin_date is not null and end_date is not null and cip is not null and school is not null
             and signature not in (select signature from valid) and fund_variants=1
             qualify row_number() over(partition by signature order by fy,sid,pid)=1""")
    db.execute("""create or replace table cpt as with person as (select fy,pid,school,state,city,
        bool_or(kind='cpt' and auth<make_date(fy,10,1) and coalesce(auth_end,auth)>=make_date(fy-1,10,1)) has_cpt,
        bool_or(kind='cpt' and auth between begin_date and begin_date+30 and auth>=make_date(fy-1,10,1) and auth<make_date(fy,10,1)) early,
        bool_or(kind='opt' and a0<make_date(fy,10,1) and coalesce(a1,a0)>=make_date(fy-1,10,1)) has_opt
        from raw where fy>=2010 and begin_date<make_date(fy,10,1) and (end_date>=make_date(fy-1,10,1)
            or auth_end>=make_date(fy-1,10,1) or a1>=make_date(fy-1,10,1)) group by all)
        select fy,school,city,state,count(*) n_students, count_if(has_cpt) n_any_cpt,
        count_if(early) n_cpt_le30,count_if(has_opt) n_opt from person group by all""")


if __name__ == "__main__":
    main()
