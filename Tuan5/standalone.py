"""Cụm Spark Standalone riêng trên Windows, hai tiến trình Worker."""
from pathlib import Path
import os, sys, shutil, subprocess, time, json, urllib.request, tempfile
import pyspark

home=Path(pyspark.__file__).parent
jdk=Path(shutil.which('javac')).parent.parent
os.environ.update(SPARK_HOME=str(home), JAVA_HOME=str(jdk), SPARK_SCALA_VERSION='2.12',
                  SPARK_LOCAL_IP='127.0.0.1', PYSPARK_PYTHON=sys.executable)
processes=[]
def start(name,cls,args):
    cmd=[str(jdk/'bin/java.exe'),'-Xmx384m','-XX:ActiveProcessorCount=2','-Dspark.home='+str(home),
         '-cp',str(home/'jars/*'),'org.apache.spark.deploy.'+cls,
         '--host','127.0.0.1']+args
    with open(name+'.log','w') as out:
        processes.append(subprocess.Popen(cmd,stdout=out,stderr=subprocess.STDOUT))
def wait(n):
    for i in range(100):
        if any(p.poll() is not None for p in processes):
            raise RuntimeError('Xem master.log, worker1.log, worker2.log')
        try:
            with urllib.request.urlopen('http://127.0.0.1:18080/json/',timeout=3) as f:
                status=json.load(f)
            if status['aliveworkers']==n:
                Path('workers.json').write_text(json.dumps(status,indent=2))
                return
        except OSError: pass
        time.sleep(1)
    raise TimeoutError()
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    try:
        start('master','master.Master',['--port','17077','--webui-port','18080'])
        wait(0)
        for i in [1,2]:
            start('worker'+str(i),'worker.Worker',['--webui-port',str(18080+i),
                  '--cores','1','--memory','1024m','--work-dir',str(Path(folder)/str(i)),
                  'spark://127.0.0.1:17077'])
        wait(2)
        subprocess.run([sys.executable,'-X','utf8','app.py','cluster'],check=True)
    finally:
        for p in reversed(processes):
            if p.poll() is None:p.terminate()
            p.wait()
