"""Amazon Metadata — Nguyễn Tiến Đạt, 2001230161."""
import sys, os, time, json
from pathlib import Path

if sys.platform == 'win32':
    import shutil
    os.environ['JAVA_HOME'] = str(Path(shutil.which('javac')).parent.parent)
    os.environ['PYSPARK_PYTHON'] = sys.executable
    os.environ['SPARK_LOCAL_IP'] = '127.0.0.1'
    os.environ['JAVA_TOOL_OPTIONS'] = '-XX:ActiveProcessorCount=3'
from pyspark.sql import SparkSession, functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml.classification import DecisionTreeClassifier, RandomForestClassifier, LogisticRegression, GBTClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator

mode = sys.argv[1] if len(sys.argv)>1 else 'local'
master = {'local':'local[2]', 'cluster':'spark://127.0.0.1:17077',
          'docker':'spark://hadoop-master:7077'}[mode]
path = (sys.argv[2] if len(sys.argv)>2 else
        (Path(__file__).resolve().parents[1]/'Tuan3/amazon_metadata.csv').as_uri())
spark = (SparkSession.builder.master(master).appName('AmazonMetadata-2001230161')
         .config('spark.sql.shuffle.partitions','4')
         .config('spark.sql.files.maxPartitionBytes', 16777216)
         .config('spark.executor.memory','768m')
         .config('spark.executor.cores',1)
         .config('spark.cores.max',2)
         .config('spark.ui.port',4050)
         .config('spark.ui.showConsoleProgress','false')
         .config('spark.driver.memory','2g').getOrCreate())
sc = spark.sparkContext
sc.setLogLevel('ERROR')
result = dict(master=sc.master,version=spark.version,app=sc.applicationId,models=[])
def save():
    Path(mode+'.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result,flush=True)

df = spark.read.csv(path,header=True,schema='price double,salesRank double,brand string,categories string')
df = df.na.drop().withColumn('category',F.split('categories',' > ')[1]).na.drop()
data = df.select('price','salesRank','brand','category').cache()
result['rows'] = data.count()
train,test = [x.cache() for x in data.randomSplit([.8,.2],seed=42)]
result['train'],result['test'] = train.count(),test.count()
data.unpersist()
save()
def evaluate(tr,te,models,task):
    prep = Pipeline(stages=[
        StringIndexer(inputCol='category',outputCol='label'),
        StringIndexer(inputCol='brand',outputCol='brandIndex'),
        VectorAssembler(inputCols=['price','salesRank','brandIndex'],outputCol='features')
    ]).fit(tr)
    x,y = [prep.transform(s).select('features','label').cache() for s in (tr,te)]
    n,m=x.count(),y.count()
    result[task] = dict(train=n,test=m,labels=prep.stages[0].labels,
                        baseline=y.filter('label = 0').count()/m)
    metric=MulticlassClassificationEvaluator(metricName='accuracy')
    for name,clf in models:
        t=time.perf_counter()
        model=clf.fit(x)
        s=time.perf_counter()
        acc=metric.evaluate(model.transform(y))
        result['models'].append(dict(name=name,task=task,accuracy=acc,
            fit=s-t,score=time.perf_counter()-s))
        save()
    x.unpersist()
    y.unpersist()

models=[('Decision Tree',DecisionTreeClassifier(seed=42)),
        ('Random Forest 20',RandomForestClassifier(numTrees=20,seed=42)),
        ('Logistic Regression',LogisticRegression(maxIter=20))]
if mode=='local':
    models.append(('Random Forest 100',RandomForestClassifier(numTrees=100,seed=42)))
evaluate(train,test,models,'multi')
both=F.col('category').isin('Books','Home & Kitchen')
evaluate(train.filter(both),test.filter(both),[
    ('GBT 10',GBTClassifier(maxIter=10,seed=42)),
    ('Random Forest 20',RandomForestClassifier(numTrees=20,seed=42))],'binary')
spark.stop()
