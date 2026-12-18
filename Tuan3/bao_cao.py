from pathlib import Path
import datetime, re, subprocess, sys, time, tempfile, shutil
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image
import os, html, json

root = Path(__file__).resolve().parent
os.chdir(root)
stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
live = '--run' in sys.argv
out = root/'ketqua'/stamp if live else root/'ketqua'
if '--from' in sys.argv:
    out = Path(sys.argv[sys.argv.index('--from')+1]).resolve()
errors = []

def docker(*args):
    return ['docker','compose','exec','-T',*args]

def shot(name, url):
    try:
        browser = next(p for p in [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'] if Path(p).exists())
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            subprocess.run([browser,'--headless','--disable-gpu','--no-first-run',
                '--user-data-dir='+temp,'--window-size=1500,930','--virtual-time-budget=6000',
                '--screenshot='+str(out/(name+'.png')),url],timeout=22,check=True,
                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    except Exception as ex:
        errors.append(f'{url} {ex}')

def execute():
    out.mkdir(parents=True)
    subprocess.run(['docker','compose','up','-d'],check=True)
    for i in range(90):
        if not subprocess.call(docker('hadoop-master','bash','-c',
            "curl -fsS http://hadoop-master:8080/json/ | grep -Eq '\"aliveworkers\" *: *2' && "
            "curl -fsS -H 'Accept: application/json' http://hadoop-master:8088/ws/v1/cluster/metrics | grep -Eq '\"activeNodes\" *: *2' && "
            "curl -fsS 'http://hadoop-master:9870/jmx?qry=Hadoop:service=NameNode,name=FSNamesystemState' | grep -Eq '\"NumLiveDataNodes\" *: *2'"),
            stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL):
            break
        time.sleep(3)
    else:
        raise RuntimeError('Cụm chưa đủ hai nút. Xem docker compose logs.')
    subprocess.run(docker('hadoop-master','hdfs','dfsadmin','-safemode','wait'),check=True,timeout=180)
    for host in ['hadoop-master','hadoop-slave1','hadoop-slave2']:
        result = subprocess.check_output(docker(host,'jps'))
        (out/(host+'.txt')).write_bytes(result)
        print(host,result.decode(),flush=True)
    for n in '123':
        print('Bài',n,flush=True)
        with (out/f'bai{n}.txt').open('wb') as log:
            with subprocess.Popen(docker('hadoop-master','bash','bai.sh',n),
                                  stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as proc:
                for line in proc.stdout:
                    log.write(line)
                    print(line.decode('utf8','replace').rstrip(),flush=True)
                    if n=='3' and b'Executors' in line and b'm\xc3\xa0n' in line:
                        shot('executors','http://localhost:4040/executors/')
                        shot('app','http://localhost:8080/')
            if proc.returncode:
                errors.append('Bài '+n+' gặp lỗi, xem '+str(log.name))
        if n=='1':
            shot('hdfs','http://localhost:9870/dfshealth.html#tab-datanode')
            shot('yarn','http://localhost:8088/cluster')
            shot('spark','http://localhost:8080/')

if live:
    try:
        execute()
    except Exception as e:
        errors.append(str(e))

def read(name):
    f=out/(name+'.txt')
    return f.read_text(encoding='utf8',errors='replace') if f.exists() else ''

def capture_log(key,content):
    if not live or not content.strip(): return
    file=out/(key+'.html')
    file.write_text('<meta charset="utf-8"><style>body{background:#182538;color:white;margin:32px}pre{font:22px Consolas;white-space:pre-wrap;overflow-wrap:anywhere}</style><pre>'+html.escape(content)+'</pre>',encoding='utf8')
    shot(key,file.as_uri())
capture_log('jps','\n'.join([host+'   jps\n'+read(host) for host in ['hadoop-master','hadoop-slave1','hadoop-slave2'] if read(host)]))
capture_log('fsck','\n'.join(l for l in read('bai2').splitlines() if 'len=' in l or 'Status:' in l or '1987.csv' in l or 'Total blocks' in l))
capture_log('wordcount','\n'.join(l for l in read('bai3').splitlines() if re.match(r'^(Master spark://|hadoop\t|hdfs\t|reads\t|spark\t|yarn\t)',l)))
doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21)
sec.page_height=Cm(29.7)
sec.left_margin=sec.right_margin=Cm(2.1)
sec.top_margin=sec.bottom_margin=Cm(2)
doc.core_properties.author='Nguyễn Tiến Đạt'
doc.core_properties.title='Thực hành tuần 3 – Hadoop, YARN và Spark'
for style,size in [('Normal',12),('Heading 1',16),('Heading 2',13)]:
    st=doc.styles[style]
    st.font.name='Arial'
    st.font.size=Pt(size)
    st.font.color.rgb=RGBColor.from_string('172D45' if style!='Normal' else '202A33')
    st.paragraph_format.space_after=Pt(6)
    st.paragraph_format.line_spacing=1.12
def label(p,s):
    r=p.add_run(s)
    r.font.size=Pt(9)
    r.bold=True
    r.font.color.rgb=RGBColor.from_string('006B71')
label(sec.header.paragraphs[0],'THỰC HÀNH XỬ LÝ DỮ LIỆU LỚN                                TUẦN 03')
foot=sec.footer.paragraphs[0]
label(foot,'Nguyễn Tiến Đạt     2001230161                                                  Trang ')
field=OxmlElement('w:fldSimple')
field.set(qn('w:instr'),'PAGE')
foot._p.append(field)
p=doc.add_paragraph
def h(t):
    doc.add_heading(t,2)
def page(t):
    doc.add_heading(t,1).paragraph_format.page_break_before=True
def code(s):
    a=p()
    a.paragraph_format.line_spacing=1.04
    r=a.add_run(s)
    r.font.name='Consolas'
    r.font.size=Pt(10)
def table(rows,widths):
    t=doc.add_table(rows=0,cols=len(widths))
    t.autofit=False
    for c,w in zip(t.columns,widths): c.width=Cm(w)
    for i,row in enumerate(rows):
        tr=t.add_row()
        tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        if not i: tr._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        for c,v,w in zip(tr.cells,row,widths):
            c.width=Cm(w)
            sh=OxmlElement('w:shd')
            sh.set(qn('w:fill'),'214562' if not i else ('EAF1F5' if i%2 else 'F5F8FA'))
            c._tc.get_or_add_tcPr().append(sh)
            a=c.paragraphs[0]
            a.paragraph_format.space_before=Pt(4)
            a.paragraph_format.space_after=Pt(4)
            r=a.add_run(str(v))
            r.font.size=Pt(10.5)
            if not i:
                r.bold=True
                r.font.color.rgb=RGBColor.from_string('FFFFFF')
def fig(key,title,height=9):
    file=out/(key+'.png')
    if (out/(key+'_terminal.png')).exists(): file=out/(key+'_terminal.png')
    elif (out/(key+'.html')).exists(): title+=' (trích nhật ký)'
    a=p()
    a.alignment=1
    a.paragraph_format.keep_with_next=True
    if file.exists():
        with Image.open(file) as im:
            width=min(16.7,height*im.width/im.height)
        a.add_run().add_picture(str(file),width=Cm(width))
    else:
        a.paragraph_format.space_before=Pt(height*9)
        a.paragraph_format.space_after=Pt(height*9)
        label(a,'[Chèn ảnh '+key+'.png]')
    b=p()
    b.alignment=1
    b.add_run(title).italic=True
doc.add_heading('Báo cáo thực hành tuần 3',1)
h('Vận hành cụm Hadoop và xử lý dữ liệu với Spark')
p('Sinh viên Nguyễn Tiến Đạt     •     MSSV 2001230161'.replace('     •     ','      '))
p('Mục tiêu của buổi thực hành là kiểm tra cách ba máy phối hợp lưu trữ dữ liệu chuyến bay và phân phối công việc đếm từ. Hai phép kiểm tra chính là xác định vị trí bản sao của từng block và quan sát các executor khi ứng dụng Spark đang chạy.')
h('Bài 1. Khởi động và kiểm tra các dịch vụ')
p('Từ thư mục Tuan3, em dùng Docker Compose để khởi động ba container. Mỗi container chạy node.sh bằng tài khoản hadoopuser. Cấu hình sử dụng Hadoop 3.3.6, Spark 3.5.3 và Java 11.')
code('docker compose up -d\ndocker compose exec -T hadoop-master jps\ndocker compose exec -T hadoop-slave1 jps\ndocker compose exec -T hadoop-slave2 jps')
rows=[['Máy','Tiến trình cần có','Kết quả jps (PID và tên)']]
for host in ['hadoop-master','hadoop-slave1','hadoop-slave2']:
    names='NameNode, SecondaryNameNode, ResourceManager, Master' if host.endswith('master') else 'DataNode, NodeManager, Worker'
    rows.append([host,names,read(host).strip() or '…'])
table(rows,[3.4,6.1,7.3])
p('NameNode quản lý thông tin tệp và vị trí block. DataNode giữ dữ liệu. ResourceManager và NodeManager quản lý tài nguyên YARN. Trong bài đếm từ, Spark Master trực tiếp điều phối hai Worker ở chế độ Standalone.')
fig('jps','Hình 1. Các tiến trình Java trên Master và hai Slave.',4)
page('Bài 1. Giám sát HDFS và YARN')
p('Em đối chiếu danh sách DataNode với các nút mà ResourceManager quản lý. Một máy có thể chạy DataNode nhưng chưa đăng ký NodeManager, nên cần kiểm tra cả hai giao diện.')
fig('hdfs','Hình 2. Danh sách DataNode trên NameNode UI, cổng 9870.')
fig('yarn','Hình 3. Số nút hoạt động trên ResourceManager UI, cổng 8088.')
def find(pattern,s):
    m=re.search(pattern,s,re.M)
    return m.group(1) if m else '…'
a=read('bai1')
live_nodes=find(r'Live datanodes\s*\((\d+)\)',a)
active=find(r'Total Nodes:\s*(\d+)',a)
workers=find(r'"aliveworkers"\s*:\s*(\d+)',a)
if (out/'spark.json').exists():
    def metric(name):
        return json.loads((out/(name+'.json')).read_bytes())
    dfs=metric('hdfs')['beans'][0]
    yarn=metric('yarn')['clusterMetrics']
    spark=metric('spark')
    live_nodes=str(dfs['NumLiveDataNodes'])
    active=str(yarn['activeNodes'])
    workers=str(spark['aliveworkers'])
    p('Số liệu thu trực tiếp qua API quản trị lúc '+datetime.datetime.fromtimestamp((out/'spark.json').stat().st_mtime).strftime('%H:%M ngày %d/%m/%Y')+'.')
    p(f"HDFS có {dfs['NumInServiceLiveDataNodes']} DataNode đang phục vụ và {dfs['NumDeadDataNodes']} DataNode mất kết nối. YARN ghi nhận {yarn['unhealthyNodes']} nút không khỏe. Hai Worker cung cấp tổng cộng {spark['cores']} lõi và {spark['memory']} MiB bộ nhớ cho Spark.")
    table([['Địa chỉ Worker','Trạng thái','Lõi','Bộ nhớ (MiB)']]+[[w['host'],w['state'],w['cores'],w['memory']] for w in spark['workers']],[5,4,3,4.8])
page('Bài 1. Kiểm tra Spark Standalone')
fig('spark','Hình 4. Danh sách Worker đăng ký với Spark Master, cổng 8080.',10)
h('Đối chiếu kết quả')
table([['Dịch vụ','Chỉ số theo dõi','Yêu cầu','Ghi nhận'],['HDFS','Live DataNodes',2,live_nodes],['YARN','Nút RUNNING',2,active],['Spark','Workers ALIVE',2,workers]],[3.2,6.4,3.6,3.6])
code('hdfs dfsadmin -report\nyarn node -list\ncurl -fsS http://hadoop-master:8080/json/')
p('Cả ba dịch vụ đều ghi nhận hai nút hoạt động.' if [live_nodes,active,workers]==['2']*3 else 'Điều kiện sẵn sàng gồm hai DataNode ở trạng thái In Service, hai NodeManager đang hoạt động và hai Spark Worker ở trạng thái ALIVE.')
h('Phân biệt hai cách quản lý tài nguyên')
p('Cổng 8088 hiển thị tài nguyên do YARN quản lý. Địa chỉ spark://hadoop-master:7077 trong lệnh nộp ứng dụng chọn Spark Standalone. Vì vậy, để theo dõi WordCount, em xem danh sách ứng dụng tại cổng 8080 và chi tiết executor tại cổng 4040.')
page('Bài 2. Phân tích cách HDFS lưu tệp chuyến bay')
p('Bộ dữ liệu Data Expo 2009 gồm các bản ghi chuyến bay tại Hoa Kỳ. Bài thực hành sử dụng mười tệp từ 1987.csv đến 1996.csv. Chương trình download.py kiểm tra tiêu đề 29 trường và năm ở dòng dữ liệu đầu tiên trước khi nạp tệp.')
p('Nguồn dữ liệu là Harvard Dataverse, DOI 10.7910/DVN/HG7NV7.')
h('Nạp dữ liệu từ Master')
code('python3 download.py\nhdfs dfs -mkdir -p /dataexpo/input\nfor y in {1987..1996}; do\n  hdfs dfs -put ~/dataexpo/$y.csv /dataexpo/input/\ndone\nhdfs dfs -ls -h /dataexpo/input\nhdfs fsck /dataexpo/input/1987.csv -files -blocks -locations')
p('Khi chạy lại, bai.sh bỏ qua tệp đã có cùng kích thước và dừng nếu kích thước khác. Lệnh ls cho biết dung lượng hiển thị, còn stat trả về số byte để tính số block.')
b=read('bai2')
size=find(r'1987.csv (\d+) bytes',b)
unit=find(r'block size (\d+)',b)
count=find(r'Total blocks \(validated\):\s*(\d+)',b)
status=find(r'Status:\s*(\w+)',b)
h('Kết quả kiểm tra 1987.csv')
table([['Dung lượng (byte)','Cỡ block (byte)','Số block','Trạng thái'],[size,unit,count,status]],[5,4.6,3.2,4])
blocks=[]
for line in b.splitlines():
    block=find(r'(blk_-?\d+(?:_\d+)?)',line)
    if block!='…' and 'len=' in line:
        ips=list(dict.fromkeys(re.findall(r'(\d+\.\d+\.\d+\.\d+):\d+',line)))
        blocks.append([block,find(r'len=(\d+)',line),', '.join(ips) or '…'])
table([['Mã block','Độ dài (byte)','IP các DataNode giữ bản sao']]+(blocks or [['…','…','…']]),[6.4,3.6,6.8])
p('Số block được tính bằng cách chia dung lượng tệp cho cỡ block rồi làm tròn lên. Hệ số sao chép bằng 2 nghĩa là mỗi block cần hai bản sao trên hai DataNode khác nhau. Các bản sao có cùng mã block chỉ được tính một lần.')
if size.isdigit() and unit.isdigit() and int(unit):
    k=(int(size)+int(unit)-1)//int(unit)
    p(f'Từ {size} byte và cỡ block {unit} byte, kết quả tính là {k} block. Lệnh fsck ghi nhận {count} block.')
page('Bài 2. Minh chứng lưu trữ trên HDFS')
listing=[l for l in b.splitlines() if re.search(r'/dataexpo/input/\d{4}\.csv$',l) and l.startswith('-')]
h('Danh sách tệp trên HDFS')
code('\n'.join(listing) or '[Dán kết quả hdfs dfs -ls -h /dataexpo/input]')
h('Vị trí các bản sao')
lines=[l for l in b.splitlines() if 'len=' in l or 'Total blocks (validated)' in l or 'Status:' in l or 'is HEALTHY' in l]
code('\n'.join(lines) or '[Dán kết quả hdfs fsck của 1987.csv]')
fig('fsck','Hình 5. Kết quả kiểm tra block và vị trí bản sao của 1987.csv.',8)
page('Bài 3. Đếm từ bằng Spark Standalone')
h('Dữ liệu đầu vào và lệnh thực thi')
code((root/'wordcount_in.txt').read_text().strip())
code('hdfs dfs -put wordcount_in.txt /dataexpo/wordcount_in.txt\nspark-submit --master spark://hadoop-master:7077 \\\n  --conf spark.driver.host=hadoop-master \\\n  --executor-cores 1 --total-executor-cores 2 \\\n  --executor-memory 512m wordCount.py 120')
p('Em đọc tệp trực tiếp từ HDFS và yêu cầu ít nhất hai phân vùng. Hàm flatMap chuyển mỗi dòng thành các từ viết thường. Mỗi từ nhận giá trị 1, sau đó reduceByKey cộng các giá trị có cùng khóa. Chương trình giữ phiên Spark thêm 120 giây để quan sát executor.')
h('Mã nguồn wordCount.py')
code((root/'wordCount.py').read_text(encoding='utf8').strip())
h('Đối chiếu với phép đếm thủ công')
c=read('bai3')
words=['hadoop','hdfs','reads','spark','yarn']
actual=[find('^'+w+r'\s+(\d+)\s*$',c) for w in words]
table([['Từ']+words,['Đếm tay',2,2,1,3,1],['Spark']+actual],[3.3]+[2.7]*5)
p('Kết quả Spark khớp với cả năm giá trị đếm tay. Tổng tần suất bằng 9, trong đó spark xuất hiện nhiều nhất với 3 lần.' if actual==['2','2','1','3','1'] else 'Tệp mẫu có 9 lượt từ và 5 từ khác nhau. Từ spark xuất hiện ở cả ba dòng nên có tần suất dự kiến cao nhất.')
page('Bài 3. Kết quả chạy và phân bổ executor')
code(find(r'^(Master spark://.*Application ID.*)$',c)+'\n'+'\n'.join(l for l in c.splitlines() if re.match(r'^(hadoop|hdfs|reads|spark|yarn)\t',l)))
fig('wordcount','Hình 6. Kết quả WordCount trên máy Master.',4)
fig('app','Hình 7. Ứng dụng WordCount trên Spark Master.',7.6)
fig('executors','Hình 8. Các executor của ứng dụng, không tính dòng driver.',7.6)
p('Mỗi Worker được cấp một lõi. Với yêu cầu hai lõi và một lõi cho mỗi executor, ứng dụng cần hai Worker để nhận đủ tài nguyên. Địa chỉ của từng executor cho biết máy nào đã tham gia xử lý.')
filename='2001230161_NguyenTienDat_Tuan3'+('_'+stamp if live or '--from' in sys.argv else '')+'.docx'
doc.save(filename)
print(root/filename)
for e in errors: print(e)
if errors: sys.exit(1)
