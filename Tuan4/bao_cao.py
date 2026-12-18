from pathlib import Path
import sys
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from bieu_do import data
import pandas as pd

dest=Path(sys.argv[1])
pig=dest.name!='doi_chieu'
t,c,o=data(dest)
if pig and Path('doi_chieu').exists():
    for x,y in zip((t,c,o),data('doi_chieu')):
        pd.testing.assert_frame_equal(x.reset_index(drop=True),y.reset_index(drop=True),
                                      check_dtype=False,rtol=1e-6,atol=1e-6)
name='2001230161_NguyenTienDat'
doc=Document()
doc.core_properties.author='Nguyễn Tiến Đạt'
sec=doc.sections[0]
sec.page_width,sec.page_height=Cm(21),Cm(29.7)
sec.left_margin=sec.right_margin=Cm(2)
sec.top_margin=sec.bottom_margin=Cm(2)
for s,pt in [('Normal',11.5),('Heading 1',17),('Heading 2',13)]:
    st=doc.styles[s]
    st.font.name='Arial'
    st.font.size=Pt(pt)
    st.font.color.rgb=RGBColor.from_string('163C56' if s!='Normal' else '202D37')
    st.paragraph_format.line_spacing=1.1
    st.paragraph_format.space_after=Pt(6)
p=doc.add_paragraph
def label(a,text):
    r=a.add_run(text)
    r.font.size=Pt(9)
    r.bold=True
    r.font.color.rgb=RGBColor.from_string('146866')
label(sec.header.paragraphs[0],'THỰC HÀNH XỬ LÝ DỮ LIỆU LỚN                                    TUẦN 04')
f=sec.footer.paragraphs[0]
label(f,'Nguyễn Tiến Đạt      2001230161                                                  Trang ')
el=OxmlElement('w:fldSimple')
el.set(qn('w:instr'),'PAGE')
f._p.append(el)
def page(text):
    doc.add_heading(text,1).paragraph_format.page_break_before=True
def h(text):doc.add_heading(text,2)
def fmt(v,n=0):return f'{v:,.{n}f}'.translate(str.maketrans(',.','.,'))
def table(headers,rows,width):
    tb=doc.add_table(rows=0,cols=len(width))
    tb.autofit=False
    for col,w in zip(tb.columns,width):col.width=Cm(w)
    for i,row in enumerate([headers]+rows):
        tr=tb.add_row()
        if not i: tr._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        for j,(cell,v,w) in enumerate(zip(tr.cells,row,width)):
            cell.width=Cm(w)
            sh=OxmlElement('w:shd')
            sh.set(qn('w:fill'),'194967' if not i else ('E8F1F5' if i%2 else 'F5F8FA'))
            cell._tc.get_or_add_tcPr().append(sh)
            a=cell.paragraphs[0]
            if j:a.alignment=2
            a.paragraph_format.space_before=Pt(4)
            a.paragraph_format.space_after=Pt(4)
            r=a.add_run(str(v))
            r.font.size=Pt(10.5)
            if not i:
                r.bold=True
                r.font.color.rgb=RGBColor.from_string('FFFFFF')
def comment(text):
    a=p(text)
    a.paragraph_format.space_before=Pt(8)
def code(text):
    a=p()
    r=a.add_run(text.strip())
    r.font.name='Consolas'
    r.font.size=Pt(9)
    a.paragraph_format.line_spacing=Pt(11.5)

doc.add_heading('Phân tích độ trễ chuyến bay, 1987–1996',1)
p('Nguyễn Tiến Đạt      MSSV 2001230161      Báo cáo thực hành tuần 4')
p('Bộ dữ liệu Data Expo 2009 gồm mười tệp CSV, mỗi tệp có 29 trường. Em dùng mã hãng, sân bay đi, tháng, trạng thái hủy và số phút trễ để phân tích lịch bay. Nguồn dữ liệu là Harvard Dataverse, DOI 10.7910/DVN/HG7NV7.')
p('Các bảng và biểu đồ được tổng hợp từ các tệp part-* tải về từ HDFS sau khi chạy Pig trên YARN.' if pig else 'Bản đối chiếu này dùng pandas để tổng hợp trực tiếp mười tệp CSV đã nạp lên HDFS ở tuần 3. Phụ lục trình bày mã Pig Latin để thực hiện cùng phép tính trên cụm. Chưa có kết quả chạy Pig trong bản này.')
h('Bài 4. Tổng thời gian trễ theo tháng')
p('Mỗi tháng gộp các năm có dữ liệu. Em chỉ cộng số phút dương ở từng cột. Nếu một chuyến khởi hành muộn nhưng đến sớm, phần đến sớm không làm giảm số phút trễ khởi hành.')
table(['Tháng','Trễ đến (phút)','Trễ đi (phút)','Tổng (phút)'],[[x.month,fmt(x.arr),fmt(x.dep),fmt(x.total)] for x in t.itertuples()],[2.3,4.9,4.9,4.9])
lo=t.loc[t.total.idxmin()]
hi=t.loc[t.total.idxmax()]
comment(f'Tháng {int(lo.month)} có tổng thời gian trễ thấp nhất ({fmt(lo.total)} phút). Tháng {int(hi.month)} cao nhất ({fmt(hi.total)} phút), chênh {fmt(hi.total-lo.total)} phút. Tổng này tính cả trễ đi lẫn trễ đến nên một chuyến có thể đóng góp vào cả hai cột.')
page('Bài 5. Năm hãng có độ trễ đến thấp nhất')
p('Em loại các chuyến bị hủy và đếm toàn bộ chuyến còn lại của từng hãng. Khi tính trung bình, em bỏ giá trị ArrDelay bị thiếu và giữ số âm vì số âm biểu thị số phút đến sớm.')
table(['Hạng','Mã hãng','Chuyến không hủy','Trễ đến TB (phút)'],[[i,x.carrier,fmt(x.n),fmt(x.avg,3)] for i,x in enumerate(c.itertuples(),1)],[2,3,6,6])
comment(f'{c.carrier.iloc[0]} đứng đầu với mức trung bình {fmt(c.avg.iloc[0],3)} phút trên chỉ tiêu trễ đến. Chênh lệch giữa hạng nhất và hạng năm là {fmt(c.avg.iloc[-1]-c.avg.iloc[0],3)} phút. Chỉ tiêu này không cho biết tỷ lệ các chuyến đến đúng giờ.')
h('Bài 6. Mười sân bay có tổng trễ khởi hành cao nhất')
p('Em nhóm toàn bộ bản ghi theo Origin, đếm số bản ghi của từng sân bay và chỉ cộng DepDelay dương. Cột số chuyến bao gồm cả bản ghi hủy chuyến vì bài 6 không đặt điều kiện Cancelled.')
table(['Hạng','Sân bay','Số chuyến','Trễ đi (phút)','Trễ đi (giờ)'],[[i,x.airport,fmt(x.n),fmt(x.minutes),fmt(x.minutes/60,1)] for i,x in enumerate(o.itertuples(),1)],[1.8,2.6,4,4.4,4.2])
comment(f'{o.airport.iloc[0]} có tổng thời gian trễ cao nhất, hơn {o.airport.iloc[1]} khoảng {fmt((o.minutes.iloc[0]-o.minutes.iloc[1])/60,1)} giờ. Sân bay có nhiều chuyến có thể tích lũy nhiều giờ trễ ngay cả khi mức trễ bình quân thấp.')
page('Bài 7. Tỷ lệ chuyến bay bị trễ')
p('Mẫu số là số chuyến không bị hủy. Một chuyến được tính vào tử số đúng một lần nếu ArrDelay hoặc DepDelay lớn hơn 0. Tỷ lệ trễ bằng số chuyến trễ chia cho số chuyến thực hiện, nhân 100.')
table(['Tháng','Chuyến thực hiện','Chuyến bị trễ','Tỷ lệ (%)'],[[x.month,fmt(x.n),fmt(x.late),fmt(x.rate,2)] for x in t.itertuples()]+[['Chung',fmt(t.n.sum()),fmt(t.late.sum()),fmt(100*t.late.sum()/t.n.sum(),2)]],[2.3,5.7,5,4])
high=t.loc[t.rate.idxmax()]
low=t.loc[t.rate.idxmin()]
comment(f'Tỷ lệ trễ cao nhất vào tháng {int(high.month)} ({fmt(high.rate,2)}%) và thấp nhất vào tháng {int(low.month)} ({fmt(low.rate,2)}%). Khoảng cách là {fmt(high.rate-low.rate,2)} điểm phần trăm. Tỷ lệ chung được tính từ tổng số chuyến để phản ánh quy mô khác nhau của từng tháng.')
h('Đối chiếu với tổng thời gian trễ')
p('Tháng 10 có nhiều chuyến thực hiện nhất nhưng tổng thời gian trễ thấp hơn tháng 12. Số chuyến, tỷ lệ trễ và số phút mỗi lần trễ đều có thể ảnh hưởng đến tổng thời gian trễ. Dữ liệu tổng hợp chưa đủ để kết luận nguyên nhân.')
h('Đường dẫn kết quả theo đề bài')
code('/dataexpo/out_month_delay       /dataexpo/out_top5_carrier\n/dataexpo/out_top10_origin      /dataexpo/out_month_rate')
page('Bài 8. Trực quan hóa kết quả')
doc.add_picture(str(dest/'thang.png'),width=Cm(16.4))
p('Biểu đồ 1. Trục trái biểu diễn tổng số phút trễ chia cho 60. Trục phải biểu diễn tỷ lệ chuyến trễ. Cả hai chỉ tiêu đều thấp nhất vào tháng 9 và cao nhất vào tháng 12.')
doc.add_picture(str(dest/'san_bay.png'),width=Cm(16.4))
p(f'Biểu đồ 2. Ba sân bay {", ".join(o.airport[:3])} đứng đầu về số giờ trễ khởi hành. Riêng {o.airport.iloc[0]} ghi nhận {fmt(o.minutes.iloc[0]/60,1)} giờ, gần gấp {fmt(o.minutes.iloc[0]/o.minutes.iloc[-1],2)} lần sân bay thứ mười.')
page('Phụ lục A. Mã Pig Latin')
p('Tệp tuan4.pig dùng PigStorage để đọc CSV. Tham số OUT chỉ thư mục HDFS tạm. Sau khi cả bốn đầu ra có dấu _SUCCESS, pig.sh chuyển chúng đến các đường dẫn quy định.')
src=Path('tuan4.pig').read_text(encoding='utf8')
first,second=src.split('-- Bài 6')
code(first)
page('Phụ lục A. Truy vấn sân bay và tỷ lệ trễ')
code('-- Bài 6'+second)
h('Lệnh thực thi và thu thập trên Master')
code('pig -x mapreduce -param OUT="$stage" -f tuan4.pig\n'+
     '\n'.join('hdfs dfs -cat /dataexpo/out_'+key+'/part-*' for key in ['month_delay','top5_carrier','top10_origin','month_rate'])+
     '\nhdfs dfs -get /dataexpo/out_* ~/pig_results/')
p('Tuan4.ps1 dùng docker compose exec để gọi Pig trên hadoop-master. Mỗi lần thu thập có thư mục riêng theo thời gian. Chương trình Python đọc các tệp part-* trong từng thư mục để tạo biểu đồ và báo cáo.')
if pig:
    for k,keys in enumerate([['month_delay','top5_carrier'],['top10_origin','month_rate']],1):
        page(f'Kết quả đọc trực tiếp từ HDFS ({k}/2)')
        for key in keys:
            h('out_'+key)
            code('hdfs dfs -cat /dataexpo/out_'+key+'/part-*')
            lines=(dest/('out_'+key+'.txt')).read_bytes()
            code(lines.decode('utf-16' if lines.startswith(b'\xff\xfe') else 'utf-8-sig').replace('\t','    '))
source=Path('bieu_do.py').read_text(encoding='utf8')
for title,piece in zip(['Đọc và ghép dữ liệu','Vẽ biểu đồ'],[source[:source.index('    fig,ax')],source[source.index('    fig,ax'):]]):
    page('Phụ lục B. '+title)
    code(piece)
output=(dest if pig else Path('.'))/(name+'.docx')
doc.save(output)
print(output.resolve())
print(t.n.sum(),t.late.sum(),100*t.late.sum()/t.n.sum())
