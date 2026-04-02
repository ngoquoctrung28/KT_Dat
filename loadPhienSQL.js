$('#phienhoc').hide();		
  
  $('#submitGetHV').click(function(){
    $("#overlay").fadeIn(100);ã
    $.ajax({
	  url : "getHvSoNhieu.php",	
      type: 'POST',
	  dataType:"TEXT",
      data : {
            submitGetHV : $('#DsKhoaHoc').val(),
			DsKhoaHoc : $('#DsKhoaHoc').val(),
			MaDK : $('#MaHocVien').val(),
			ListKhoaHoc : ListKhoaHoc
            },	  
      success: function(data){
		$('#resultHV').html(data);
      },
      error: function(data){ 
          alert('fail');
       setTimeout(function(){
        $("#overlay").fadeOut(100);
      });         
      }
    }).done(function() {
      setTimeout(function(){
        $("#overlay").fadeOut(100);
      });
    });
  });	
 
$(document).on('click', '.MaHocVien', function(){
		$('#overlay').fadeIn(100);ã			
			$('#phienhoc').show();
			var MaHocVien = $(this)[0]['attributes']['value']['value'];
            $.ajax({
                    url : 'GetHV.php',
                    type : 'post',
                    dataType:'text',
                    data : {ten : MaHocVien},
                    success : function (result)
					{ $('#resultPhienHoc').html(result); }
                }).done(function() { setTimeout(function(){ $('#overlay').fadeOut(100); },200); }); });

$(document).on('click', '.XoaHocVien', function(){
   var IdHocVien = '#'+$(this).val();
   $(IdHocVien).remove();
});
				
	$(document).on('click', '.notePhien', function() {
		$('#HuyPhienHoc').val("");
		$('#contentNote').val("");
		var DataNote = $(this).val();
		$('#HuyPhienHoc').val(DataNote);
	});
	
$('#HuyPhienHoc').click(function(){
	var DataPhienHoc = $(this).val();
	var contentNote = $('#contentNote').val();
	if (contentNote.length < 3)
	{
		alert('Ná»i dung qua ngáº¯n vui lÃ²ng nháº­p láº¡i.');
		return;
	}
	$('#overlay').fadeIn(100)
	  $.ajax({
			url : 'view/huyphien.php',
			type : 'GET',
			dataType:'text',
			data : {
				submitDel : 1,
				Data : DataPhienHoc,
				contentHP: contentNote,
			},
			success : function (data)
			{
				alert(data);
			},
			error: function(xhr, status, error){
				alert('CÃ³ lá»i xáº£y ra:' + error);
				setTimeout(function(){ $('#overlay').fadeOut(100); },500);
			}
		}).done(function() { 
			setTimeout(function(){ $('#overlay').fadeOut(100); },500); 
		}); 
});

$(document).on('click', '#CheckDuDAT', function(){
		var check = $(this)[0]['attributes']['value']['value'];
		const myArray = check.split("|");
		if (myArray[1] != 1)
		{
			alert('Há»c ViÃªn nÃ y chÆ°a Äá»§ DAT' + check);
			return;
		}
		$('#overlay').fadeIn(100);ã
        $.ajax({
        url : 'view/nhaphien.php',
        type : 'POST',
        dataType:'text',
        data : {
			submitCheckDAT : 1,
			dataContent : check
			},
        success : function (result){ 
			alert(result);}
        }).done(function() { 
			setTimeout(function(){ $('#overlay').fadeOut(100); },200);  
		}).fail(function() { 
			setTimeout(function(){ $('#overlay').fadeOut(100); },200); 
			alert('Load Fail');
		}); 
});
	
$(document).on('click', '.HuyPhien', function(){
	var DataPhienHoc = $(this).val();
	var contentNote = $('#contentNote').val();
	if (contentNote.length < 3)
	{
		alert('Ná»i dung qua ngáº¯n vui lÃ²ng nháº­p láº¡i.');
		return;
	}
	$('#overlay').fadeIn(100)
	  $.ajax({
			url : 'view/huyphien.php',
			type : 'GET',
			dataType:'text',
			data : {
				submitDel : 1,
				Data : DataPhienHoc,
				contentHP: contentNote,
			},
			success : function (data)
			{
				alert(data);
			},
			error: function(xhr, status, error){
				alert('CÃ³ lá»i xáº£y ra:' + error);
				setTimeout(function(){ $('#overlay').fadeOut(100); },500);
			}
		}).done(function() { 
			setTimeout(function(){ $('#overlay').fadeOut(100); },500); 
		}); 
});
		
$(document).on('click', '.PhienKhongViPham', function(){
		$('#overlay').fadeIn(100);
		var SessionIdNha = $(this).val();
        $.ajax({
		url : 'view/nhaphien.php',
		type : 'GET',
		dataType:'text',
		data :{
			submitNha : 1,
			SessionId : SessionIdNha
		},
		success : function (data)
		{
			alert(data);
		},
		error: function(xhr, status, error){
			alert('CÃ³ lá»i xáº£y ra:' + error);
			setTimeout(function(){ $('#overlay').fadeOut(100); },500);
		}			
        }).done(function() { 
			setTimeout(function(){ $('#overlay').fadeOut(100); },500); 
		}); 
});
$(document).on('click', '.DelGhiChuPH', function(){
	$('#overlay').fadeIn(100);
var SessionId = $(this).val();
  $.ajax({
	url : 'view/nhaphien.php',
	type : 'POST',
	dataType:'text',
	data :{
		DelNotePhien : SessionId
	},
	success : function (data)
	{
		alert(data);
	},
	error: function(xhr, status, error){
		alert('CÃ³ lá»i xáº£y ra:' + error);
		setTimeout(function(){ $('#overlay').fadeOut(100); },500);
	}	
	}).done(function() { 
	setTimeout(function(){ $('#overlay').fadeOut(100); },500); 
	}); 
});
				
$(document).on('click', '.DelPhienHocCSDL', function(){
  $('#overlay').fadeIn(100);
  $.ajax({
		url : 'view/nhaphien.php',
		type : 'GET',
		dataType:'text',
		data : {XoaPhienHocCSDL : 1,SessionId : $(this).val()},
		success : function (data)
		{
			alert(data);
		},
	error: function(xhr, status, error){
		alert('CÃ³ lá»i xáº£y ra:' + error);
		setTimeout(function(){ $('#overlay').fadeOut(100); },500);
	}		
	}).done(function() { 
	setTimeout(function(){ $('#overlay').fadeOut(100); },100); 
	}); 
});

$(document).on('click', '.LoadPhienSQL', function(){
		$('#overlay').fadeIn(100);ã			
		var IDHV = $(this)[0]['attributes']['value']['value'];
        $.ajax({
        url : 'view/LoadPhienSQL.php',
        type : 'POST',
        dataType:'text',
        data : {IDHV : IDHV},
        success : function (result)
		{ $('#resultPhienHoc').html(result); }
        }).done(function() { 
			setTimeout(function(){ $('#overlay').fadeOut(100); },200); 
			$('#phienhoc').show(); 
		}).fail(function() { 
			setTimeout(function(){ $('#overlay').fadeOut(100); },200); 
			alert('Load Fail');
		}); 
});
	


$(document).on('click', '.XemAnhPhien', function(){
$('#imageResult').html('Äang táº£i hÃ¬nh áº£nh......!');
var DataString = $(this).val();
  $.ajax({
		url : 'viewImagePHv2.php',
		type : 'POST',
		dataType:'text',
		data : {DataString : DataString},
		success : function (data)
		{
			$('#imageResult').html(data);
		},
	error: function(xhr, status, error){
		alert('CÃ³ lá»i xáº£y ra:' + error);
		setTimeout(function(){ $('#overlay').fadeOut(100); },500);
	}		
	}) 
});				

$(document).on('click', '.PostPhienHocSQL', function(){
var IDHV = $(this).val();
  $.ajax({
		url : 'PostPhienHoc.php',
		type : 'POST',
		dataType:'text',
		data : {DataPhienHoc : ListPhienHoc['Data'][IDHV]},
		success : function (data)
		{
		   alert(data);
		},
	error: function(xhr, status, error){
		alert('CÃ³ lá»i xáº£y ra:' + error);
		setTimeout(function(){ $('#overlay').fadeOut(100); },500);
	}		
	}) 
});	
				
$(document).on('click', "#TablePhienHoc tr",function () {$(this).toggleClass("bg-info text-white");});

$(document).on('click', '.coppyKiemDat', function(){
	var noiDung = $(this).attr('ktDat');
	// Táº¡o má»t element táº¡m Äá» sao chÃ©p
	var tempInput = $('<textarea>');
	$('body').append(tempInput);
	tempInput.val(noiDung).select();
	// Thá»±c hiá»n lá»nh sao chÃ©p
	document.execCommand('copy');
	// XÃ³a element táº¡m
	tempInput.remove();
});
