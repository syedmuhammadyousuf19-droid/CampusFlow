import {PGlite} from '@electric-sql/pglite'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const db=new PGlite()
await db.exec(`create role authenticated; create role anon; create schema auth; grant usage on schema auth to authenticated;
create function auth.jwt() returns jsonb language sql stable as $$ select current_setting('request.jwt.claims',true)::jsonb $$;`)
await db.exec(fs.readFileSync("supabase/migrations/202612220001_campus.sql","utf8"))
await db.exec('set role anon')
await assert.rejects(db.query('select * from public.campusflow'),/permission denied/)
await db.exec('reset role; set role authenticated')
for(const role of ['none','viewer','admin']){
 await db.query("select set_config('request.jwt.claims',$1,false)",[JSON.stringify({app_metadata:{campus_role:role}})])
 assert.equal((await db.query('select * from public.campusflow')).rows.length,role=='none'?0:1)
 const update="update public.campusflow set records='{}', revision=1 where revision=0 returning id"
 assert.equal((await db.query(update)).rows.length,role=='admin'?1:0)
 assert.equal((await db.query(update)).rows.length,0)
}
console.log("Anonymous denied, unassigned denied, viewer read only, admin update, revision guard passed")
await db.close()
