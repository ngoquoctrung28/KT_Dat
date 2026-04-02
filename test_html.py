import bs4

html = """
<tbody id="resultHV"><tr id="del92005-20251213-142247">
			 <td><button type="button" title="Load Phiên Học" class="MaHocVien btn btn-success" value="92005-20251213-142247" fdprocessedid="89em2k"><i class="bi bi-eye"></i></button>
			<button type="button" title="Load Phiên Học V2" class="LoadPhienSQL btn btn-warning" value="21708|92005-20251213-142247|1" fdprocessedid="rszm"><i class="bi bi-rocket-takeoff-fill"></i></button>
			 <br>
			 <button type="button" class="btn btn-danger XoaHocVien" value="del92005-20251213-142247" fdprocessedid="lwotc"><i class="bi bi-trash"></i></button>
			
			 <a class="btn btn-danger" href="view/XuatPhienVP.php?ten=92005-20251213-142247" target="_blank"><i class="bi bi-file-earmark-word"></i></a>
			 <br>			 
			 </td>
			  <td class="image3x4"><img width="60px" src="data:image/jpg;base64,..."></td>
			  <td>92005-20251213-142247 <br>(1) <span class="coppyKiemDat" ktdat="HẠNG B.01K16 KG 15/12/2025.
 + VŨ THỊ MỸ NGỌC 28/02/2002">715.524</span> / 19h43</td>
					<td>089302008939</td>	 
					<td>HẠNG B.01K16 KG 15/12/2025.</td>	  
			  <td>VŨ THỊ MỸ NGỌC</td>
			  <td>28/02/2002</td>
			   <td>715.524 km<br>(Đủ)</td>
				<td>19h43<br>(Đủ)</td>
				<td id="DemTest92005-20251213-142247">3h15<br>(Đủ)</td>
				<td id="STD92005-20251213-142247">???</td>				
				</tr></tbody>
"""

soup = bs4.BeautifulSoup(html, 'html.parser')
rows = soup.find_all('tr')
with open('test_html_out.txt', 'w', encoding='utf-8') as f:
    for row in rows:
        khoa_td = row.select_one('td:nth-of-type(5)')
        if khoa_td:
            f.write("SELECTOR: " + khoa_td.get_text().strip() + "\n")
        
        cols = row.find_all('td')
        if len(cols) >= 11:
            f.write("FIND_ALL INDEX 4: " + cols[4].get_text().strip() + "\n")
            
            span = row.select_one('td span.coppyKiemDat')
            if span and span.get('ktdat'):
                f.write("SPAN KTDAT: " + span.get('ktdat').split('+')[0].strip() + "\n")
