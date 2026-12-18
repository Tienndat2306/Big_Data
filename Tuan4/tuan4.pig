-- 29 trường theo thứ tự trong Data Expo 2009
raw = LOAD 'hdfs://hadoop-master:9000/dataexpo/input/*.csv'
 USING PigStorage(',') AS (
 yr:chararray, mon:int, dom:int, dow:int, dt:chararray, cdt:chararray,
 atime:chararray, catime:chararray, carrier:chararray, flight:chararray,
 tail:chararray, elapsed:chararray, scheduled:chararray, air:chararray,
 arr:chararray, dep:chararray, origin:chararray, dest:chararray,
 distance:chararray, taxiIn:chararray, taxiOut:chararray, cancelled:chararray,
 cancelCode:chararray, diverted:chararray, carrierDelay:chararray,
 weatherDelay:chararray, nasDelay:chararray, securityDelay:chararray,
 lateAircraftDelay:chararray);
data0 = FILTER raw BY yr != 'Year';
flights = FOREACH data0 GENERATE mon, carrier, origin, cancelled,
 (arr == 'NA' ? (int)null : (int)arr) AS ad,
 (dep == 'NA' ? (int)null : (int)dep) AS dd;
base = FOREACH flights GENERATE mon, carrier, origin, cancelled, ad,
 (ad IS NOT NULL AND ad > 0 ? ad : 0) AS a,
 (dd IS NOT NULL AND dd > 0 ? dd : 0) AS d;

-- Bài 4
late = FILTER base BY a > 0 OR d > 0;
gm = GROUP late BY mon;
minutes = FOREACH gm GENERATE group AS m, SUM(late.a) AS sa,
 SUM(late.d) AS sd, SUM(late.a)+SUM(late.d) AS total;
months = ORDER minutes BY m ASC PARALLEL 1;
STORE months INTO '$OUT/out_month_delay' USING PigStorage('\t');

-- Bài 5
valid = FILTER base BY cancelled == '0';
gc = GROUP valid BY carrier;
stats = FOREACH gc GENERATE group AS code, COUNT_STAR(valid) AS n,
 AVG(valid.ad) AS meanDelay;
known = FILTER stats BY meanDelay IS NOT NULL;
ranked = ORDER known BY meanDelay ASC, code ASC PARALLEL 1;
best = LIMIT ranked 5;
STORE best INTO '$OUT/out_top5_carrier' USING PigStorage('\t');

-- Bài 6
go = GROUP base BY origin;
airports = FOREACH go GENERATE group AS airport, COUNT_STAR(base) AS n,
 SUM(base.d) AS delayMin;
ordered = ORDER airports BY delayMin DESC, airport ASC PARALLEL 1;
topten = LIMIT ordered 10;
STORE topten INTO '$OUT/out_top10_origin' USING PigStorage('\t');

-- Bài 7
flags = FOREACH valid GENERATE mon, (a > 0 OR d > 0 ? 1 : 0) AS flag;
gr = GROUP flags BY mon;
rates = FOREACH gr GENERATE group AS m, COUNT_STAR(flags) AS n,
 SUM(flags.flag) AS delayed, 100.0 * SUM(flags.flag) / COUNT_STAR(flags) AS pct;
result = ORDER rates BY m ASC PARALLEL 1;
STORE result INTO '$OUT/out_month_rate' USING PigStorage('\t');
