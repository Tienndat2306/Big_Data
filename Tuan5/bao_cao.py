from docx import Document
from pathlib import Path
from docx.oxml.ns import qn
from docx.oxml import OxmlElement as E
from copy import deepcopy as cp
src=Path('2001230161_NguyenTienDat.docx')
d=Document(next(Path('../Tuan3').glob('200*.docx')))

p=d.paragraphs

from docx.shared import Pt,Cm,Twips
from io import BytesIO
import shutil
from zipfile import ZipFile
import json
body=d._element.body
def node(tag,**attrs):
 el=E('w:'+tag)
 for key,v in attrs.items():el.set(qn('w:'+key),str(v))
 return el
def replace(a,s):
 a.runs[0].text=s
 for run in a.runs[1:]:run.text=''
replace(p[5],'TUẦN 5')
replace(p[7],'PHÂN LOẠI SẢN PHẨM AMAZON METADATA VỚI APACHE SPARK MLlib')
pr=cp(d.tables[2]._tbl.tblPr)
for el in list(body)[body.index(p[14]._p)+1:-1]:body.remove(el)
body.insert(-1,cp(p[38]._p))
sep=body[-2]
for r in sep.xpath('./w:r[w:fldChar]'):sep.remove(r)
def para(i,s):
 a=d.add_paragraph()
 a._p.append(cp(p[i]._p.pPr))
 r=a.add_run(s)
 if p[i].runs[0]._r.rPr is not None:r._r.insert(0,cp(p[i].runs[0]._r.rPr))
 return a
def field(a,name,value):
 a.add_run()._r.append(node('fldChar',fldCharType='begin'))
 e=node('instrText');e.set(qn('xml:space'),'preserve');e.text=' '+name+' '
 a.add_run()._r.append(e)
 a.add_run()._r.append(node('fldChar',fldCharType='separate'))
 a.add_run(value)
 a.add_run()._r.append(node('fldChar',fldCharType='end'))
def toc(title,mark,n,sub=False):
 a=d.add_paragraph()
 a._p.append(cp(p[18 if sub else 16]._p.pPr))
 a.paragraph_format.line_spacing=1.05
 a.paragraph_format.space_before=Pt(1)
 a.paragraph_format.space_after=Pt(3)
 sep.addprevious(a._p)
 if n=='i':
  a.add_run()._r.append(node('fldChar',fldCharType='begin'))
  inst=node('instrText');inst.text=r' TOC \o "1-3" \h \z \u '
  a.add_run()._r.append(inst)
  a.add_run()._r.append(node('fldChar',fldCharType='separate'))
 link=node('hyperlink',anchor=mark)
 r=a.add_run(title);r.bold=not sub;r.font.size=Pt(11);link.append(r._r)
 a._p.append(link)
 a.add_run('\t')
 field(a,'PAGEREF '+mark+r' \h',str(n))
 return a
toc('MỤC LỤC','_Toc248522561','i')
num=0
def head(title,sub=False):
 global num,last
 if not sub:num+=1
 a=para(43 if sub else 42,title)
 if num>1 and not sub:a.paragraph_format.page_break_before=True
 ident=100+len(d.paragraphs)
 mark='_TocW4_'+str(ident)
 a._p.insert(1,node('bookmarkStart',id=ident,name=mark))
 a._p.append(node('bookmarkEnd',id=ident))
 last=toc(title,mark,num,sub)

def prose(i):para(40,i)
def code(s):
 for line in s.splitlines():
  a=para(44,line or ' ')
  if len(line)>75:a.runs[0].font.size=Pt(9)
  a.paragraph_format.keep_with_next=False
  a.paragraph_format.keep_together=True
def table(title,widths,rows):
 para(48,title)
 t=d.add_table(rows=0,cols=len(widths))
 t._tbl.replace(t._tbl.tblPr,cp(pr))
 for col,width in zip(t.columns,widths):col.width=Twips(width)
 for i,row in enumerate(rows):
  tr=t.add_row()
  props=tr._tr.get_or_add_trPr()
  props.append(node('cantSplit'))
  if not i:props.append(node('tblHeader'))
  for old,new,width in zip(row,tr.cells,widths):
   new.width=Twips(width)
   a=new.paragraphs[0];a.alignment=1
   pf=a.paragraph_format;pf.space_before=pf.space_after=Pt(2);pf.line_spacing=1.12
   pf.keep_with_next=not i
   r=a.add_run(str(old));r.bold=not i;r.font.size=Pt(11)

def fmt(x,n=0):return f'{x:,.{n}f}'.translate(str.maketrans(',.','.,'))
def pct(x):return fmt(x*100,3)+'%'
def load(mode):return json.loads(Path(mode+'.json').read_text())
local=load('local')
docker=Path('docker.json').exists() and len(load('docker')['models'])==5
cluster=load('docker' if docker else 'cluster')
runs=[('Local',local),('Cụm',cluster)]
def select(j,task):return {m['name']:m for m in j['models'] if m['task']==task}
head('1. Môi trường thực hiện')
prose('Bài thực hành tuần 5 sử dụng Apache Spark MLlib để dự đoán nhóm sản phẩm từ giá bán, thứ hạng bán hàng và thương hiệu. Em so sánh độ chính xác trên dữ liệu kiểm tra và thời gian huấn luyện khi cùng chương trình chạy theo hai cách.')
head('1.1. Cấu hình Spark',True)
prose('Phiên bản Spark 3.5.3 chạy với Java 11. Ở chế độ local, Driver sử dụng hai luồng xử lý. Ở chế độ Standalone, Master phân phối công việc cho hai Worker, mỗi Worker cấp một lõi và 768 MiB cho một executor.')
prose('Cụm Docker gồm hadoop-master, hadoop-slave1 và hadoop-slave2. Tệp CSV được gắn vào cùng đường dẫn trên ba container.' if docker else 'Em chạy Master và hai Worker thành ba tiến trình Java riêng trên cùng máy Windows. Các tiến trình dùng chung ổ đĩa và CPU. Cách bố trí này cho phép quan sát chi phí điều phối, nhưng chưa đo được hiệu năng của nhiều máy vật lý hoặc cụm Ubuntu/Docker trong đề.')
table('Bảng 1.1. Thông tin các phiên Spark.',[1500,3400,3600],[['Chế độ','Master','Mã ứng dụng']]+[[k,v['master'],v['app']] for k,v in runs])
head('1.2. Dữ liệu đầu vào',True)
prose('Tệp amazon_metadata.csv trong thư mục Tuan3 có 1.000.000 bản ghi sau khi loại dòng thiếu dữ liệu. Tệp có bốn cột, trong đó categories chứa đường dẫn phân cấp, ví dụ Categories > Home & Kitchen > Laptops > Fitness > Video.')
table('Bảng 1.2. Số giá trị phân biệt trong tệp CSV.',[2200,1900,4400],[['Cột','Số giá trị','Vai trò'],['price','105.076','Giá sản phẩm'],['salesRank','178.491','Thứ hạng bán hàng'],['brand','20','Thương hiệu'],['categories','104.547','Đường dẫn danh mục']])
head('2. Tiền xử lý dữ liệu')
head('2.1. Xác định nhãn dự đoán',True)
prose('Mã mẫu dùng toàn bộ đường dẫn categories làm nhãn. Với 104.547 đường dẫn, trung bình mỗi nhãn chỉ có khoảng 9,6 bản ghi. Em chọn cấp ngay sau Categories để dự đoán một trong 15 nhóm. Ví dụ ở mục 1.2 được gán nhãn Home & Kitchen. Kết quả chỉ phản ánh khả năng nhận dạng nhóm cấp đầu.')
prose('Tần suất của các nhóm khá đồng đều. Home & Kitchen có 66.993 bản ghi, Books có 66.980 và Automotive có 66.079. Vì thế, em đối chiếu các mô hình với quy tắc luôn dự đoán nhóm phổ biến nhất trong tập huấn luyện.')
head('2.2. Chia dữ liệu và tạo vector',True)
prose('Em gọi randomSplit với tỷ lệ 80/20 và seed 42. Pipeline chỉ học bảng mã từ tập huấn luyện rồi áp dụng cho cả hai tập. StringIndexer mã hóa nhãn và thương hiệu. VectorAssembler ghép price, salesRank và brandIndex thành vector features.')
table('Bảng 2.1. Số bản ghi dùng cho từng bài toán.',[1800,1700,2500,2500],[['Chế độ','Số lớp','Huấn luyện','Kiểm tra']]+[[k,n,fmt(v[t]['train']),fmt(v[t]['test'])] for k,v in runs for n,t in [(15,'multi'),(2,'binary')]])
head('2.3. Cách tính điểm',True)
prose('Accuracy là số dự đoán đúng chia cho số bản ghi kiểm tra. Em đo fit() riêng với bước dự đoán và đánh giá. Thời gian đọc CSV, tạo vector và nạp tập dữ liệu vào bộ nhớ đệm nằm ngoài khoảng đo này.')

head('3. Huấn luyện và đánh giá mô hình')
head('3.1. Phân loại 15 nhóm sản phẩm',True)
prose('Decision Tree chia dữ liệu theo các điều kiện trên đặc trưng. Random Forest tổng hợp dự đoán của nhiều cây. Logistic Regression ước lượng xác suất từng lớp với tối đa 20 vòng lặp. Em chạy Random Forest 20 cây ở cả hai chế độ và bổ sung 100 cây ở local theo phần 4 của đề.')
def compare(task,title):
 x,y=[select(v,task) for k,v in runs]
 rows=[['Mô hình','Local (%)','Cụm (%)','Fit local (s)','Fit cụm (s)']]
 for key,m in x.items():
  other=y.get(key)
  rows.append([{'Random Forest 20':'RF 20 cây','Random Forest 100':'RF 100 cây','GBT 10':'GBT 10 vòng'}.get(key,key),fmt(m['accuracy']*100,3),fmt(other['accuracy']*100,3) if other else '—',fmt(m['fit'],2),fmt(other['fit'],2) if other else '—'])
 table(title,[2610,1400,1400,1550,1540],rows)
compare('multi','Bảng 3.1. Độ chính xác và thời gian huấn luyện với 15 lớp.')
best=max(select(local,'multi').values(),key=lambda m:m['accuracy'])
base=local['multi']['baseline']
prose(f"Ở chế độ local, {best['name']} đạt điểm cao nhất ({pct(best['accuracy'])}). Quy tắc luôn chọn {local['multi']['labels'][0]} đạt {pct(base)}. Chênh lệch chỉ {fmt(abs(best['accuracy']-base)*100,3)} điểm phần trăm. Dấu gạch ngang biểu thị cấu hình chỉ chạy ở local.")
head('3.2. Phân loại hai nhóm bằng GBT',True)
prose('GBTClassifier trong Spark 3.5.3 chỉ xử lý nhãn nhị phân. Em lọc Books và Home & Kitchen từ từng tập đã chia, sau đó mã hóa lại thành 0 và 1. Để so sánh trên cùng dữ liệu, em huấn luyện thêm Random Forest 20 cây cho hai nhóm này.')
compare('binary','Bảng 3.2. Kết quả trên Books và Home & Kitchen.')
prose(f"Quy tắc chọn lớp phổ biến nhất đạt {pct(local['binary']['baseline'])} trên tập kiểm tra nhị phân. Random Forest đạt 50,304%, cao hơn GBT khoảng 0,45 điểm phần trăm. Cả hai vẫn gần mức 50%.")
head('4. So sánh hiệu năng và kết luận')
head('4.1. Thời gian thực thi',True)
rows=[['Bài toán','Mô hình','Local (s)','Cụm (s)','Tỷ số']]
for task in ['multi','binary']:
 for key,m in select(cluster,task).items():
  ref=select(local,task)[key]
  a,b=ref['fit']+ref['score'],m['fit']+m['score']
  rows.append(['15 lớp' if task=='multi' else '2 lớp',key,fmt(a,2),fmt(b,2),fmt(b/a,2)])
table('Bảng 4.1. Tổng thời gian huấn luyện, dự đoán và đánh giá.',[1400,2700,1500,1500,1400],rows)
prose('Tỷ số bằng thời gian chạy trên cụm chia cho thời gian local. Giá trị lớn hơn 1 cho biết cụm mất nhiều thời gian hơn. Mỗi cấu hình chỉ chạy một lần. Khi đo local, máy còn khởi động các tiến trình của cụm. Tải CPU, bộ nhớ đệm và thứ tự chạy có thể làm thay đổi thời gian.')
a20,a100=[select(local,'multi')[k] for k in ['Random Forest 20','Random Forest 100']]
prose(f"Ở local, tăng số cây từ 20 lên 100 làm thời gian huấn luyện tăng từ {fmt(a20['fit'],2)} lên {fmt(a100['fit'],2)} giây. Độ chính xác chỉ tăng {fmt(100*(a100['accuracy']-a20['accuracy']),3)} điểm phần trăm.")
head('4.2. Khả năng phân loại',True)
prose('Với 15 lớp gần cân bằng, chọn ngẫu nhiên đều có xác suất đúng khoảng 6,67%. Các mô hình cho kết quả gần mức này. Giá, thứ hạng bán hàng và thương hiệu trong tệp hiện tại chưa giúp phân biệt rõ nhóm sản phẩm.')
prose('Mã thương hiệu là số do StringIndexer gán theo tần suất. Logistic Regression có thể coi khoảng cách giữa các mã là thông tin định lượng. Có thể thử OneHotEncoder cho thương hiệu và thêm tên hoặc mô tả sản phẩm nếu có dữ liệu bổ sung.')
head('4.3. Kết luận',True)
delta=max(abs(m['accuracy']-select(local,t)[k]['accuracy']) for t in ['multi','binary'] for k,m in select(cluster,t).items())
prose(f'Chênh lệch độ chính xác lớn nhất giữa hai chế độ trên năm cấu hình tương ứng là {fmt(100*delta,4)} điểm phần trăm. Để đánh giá khả năng mở rộng, cần đo lặp lại trên các máy độc lập và giữ nguyên dữ liệu, số lõi và tham số mô hình.')

head('5. Biểu đồ đối chiếu')
for i,(filename,caption) in enumerate([('accuracy.png','Hình 5.1. Độ chính xác trên cùng 15 nhóm sản phẩm.'),('timing.png','Hình 5.2. Tổng thời gian xử lý theo cấu hình.')]):
 a=d.add_paragraph()
 a.alignment=1
 a.paragraph_format.line_spacing=1
 a.paragraph_format.keep_with_next=True
 a.add_run().add_picture(filename,width=Cm(14.8))
 para(48,caption)
prose('Biểu đồ độ chính xác chỉ gồm ba mô hình dùng chung cấu hình đa lớp. Biểu đồ thời gian tách riêng thử nghiệm hai lớp để tránh so sánh các tập huấn luyện khác kích thước.')
head('Phụ lục A. Cấu hình Spark')
code('python app.py local\n'+('powershell -File .\\Cluster.ps1' if docker else 'python standalone.py'))
source=Path('app.py').read_text(encoding='utf8')
code(source[:source.index('df = spark.read')])
head('Phụ lục B. Tạo đặc trưng và đánh giá')
code(source[source.index('df = spark.read'):source.index('models=[')])
head('Phụ lục C. Cấu hình mô hình')
code(source[source.index('models=['):])
head('Tóm tắt kết quả ghi nhận',True)
for label,v in runs:
 code(label+'    '+v['app']+'\n'+'\n'.join(f"{m['name']:22} {m['task']:8} accuracy={m['accuracy']:.6f}" for m in v['models']))
if not docker:
 head('Phụ lục D. Master và hai Worker')
 prose('Hai Worker đăng ký với Master tại cổng 17077. Giao diện giám sát Master dùng cổng 18080. Các cổng này tách biệt với cụm Docker của bài thực hành trước.')
 workers=load('workers')['workers']
 table('Bảng D.1. Tài nguyên Worker trước khi gửi ứng dụng.',[3500,1500,1800,1700],[['Địa chỉ','Lõi','RAM (MiB)','Trạng thái']]+[[str(z['host'])+':'+str(z['port']),z['cores'],z['memory'],z['state']] for z in workers])
 ex=[z for z in load('executors') if z['id']!='driver']
 table('Bảng D.2. Mẫu ghi nhận từ Spark UI khi ứng dụng đang chạy.',[1400,3100,2100,1900],[['Executor','Địa chỉ','Đã hoàn tất','Thất bại']]+[[z['id'],z['hostPort'],z['completedTasks'],z['failedTasks']] for z in ex])
 prose('Số tác vụ được ghi nhận tại thời điểm truy vấn API executors, trước khi ứng dụng kết thúc. Cả hai executor đều đã thực hiện tác vụ. Địa chỉ 127.0.0.1 cho thấy các tiến trình cùng dùng một máy.')
 head('Khởi động cụm và thu thập kết quả',True)
 prose('Chương trình standalone.py khởi chạy Master, chờ hai Worker đăng ký rồi gọi app.py ở chế độ cluster. Cuối phiên, chương trình dừng các tiến trình vừa tạo. Hai tệp local.json và cluster.json lưu độ chính xác cùng thời gian của từng mô hình.')
 code('python app.py local\npython standalone.py\npython charts.py')
 prose('Sau khi lưu đủ sáu kết quả local và năm kết quả trên cụm, cả hai lệnh trên Windows đều báo “Access denied” khi kết thúc. Nhật ký Master ghi nhận ứng dụng đã gửi yêu cầu hủy đăng ký. Các bảng sử dụng số liệu lưu trước thông báo này.')
last.add_run()._r.append(node('fldChar',fldCharType='end'))
d.core_properties.title='Báo cáo thực hành tuần 5 – Amazon Metadata'
d.core_properties.author='Nguyễn Tiến Đạt'
d.core_properties.subject='Spark MLlib'
setting=d.settings.element.find(qn('w:updateFields'))
if setting is None:d.settings.element.append(node('updateFields',val='true'))
else:setting.set(qn('w:val'),'true')
d.save(src)
print(src.resolve())
