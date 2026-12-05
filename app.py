import streamlit as st
import yfinance as yf

st.set_page_config(page_title="ระบบวิเคราะห์หุ้นอัตโนมัติ", page_icon="📈", layout="wide")

# ฐานข้อมูลหุ้นไทย SET100 และหุ้นยอดนิยม (ชื่อย่อ: ชื่อบริษัทไทย-อังกฤษ และคำค้นหา)
THAI_STOCKS_DB = {
    "PTT.BK": "PTT - บมจ. ปตท. (พลังงาน น้ำมัน ก๊าซธรรมชาติ)",
    "PTTEP.BK": "PTTEP - บมจ. ปตท. สำรวจและผลิตปิโตรเลียม (น้ำมัน พลังงาน)",
    "PTTGC.BK": "PTTGC - บมจ. พีทีที โกลบอล เคมิคอล (ปิโตรเคมี เคมีภัณฑ์)",
    "TOP.BK": "TOP - บมจ. ไทยออยล์ (โรงกลั่น น้ำมัน)",
    "BCP.BK": "BCP - บมจ. บางจาก คอร์ปอเรชั่น (โรงกลั่น ปั๊มน้ำมัน พลังงาน)",
    "OR.BK": "OR - บมจ. ปตท. น้ำมันและการค้าปลีก (ปั๊ม ปตท คาเฟ่อเมซอน Amazon)",
    "SPRC.BK": "SPRC - บมจ. สตาร์ ปิโตรเลียม รีไฟน์นิ่ง (โรงกลั่น น้ำมัน)",
    "IVL.BK": "IVL - บมจ. อินโดรามา เวนเจอร์ส (ปิโตรเคมี พลาสติก PET)",
    "GULF.BK": "GULF - บมจ. กัลฟ์ เอ็นเนอร์จี ดีเวลลอปเมนท์ (โรงไฟฟ้า พลังงาน โครงสร้างพื้นฐาน)",
    "GPSC.BK": "GPSC - บมจ. โกลบอล เพาเวอร์ ซินเนอร์ยี่ (โรงไฟฟ้า แบตเตอรี่)",
    "BGRIM.BK": "BGRIM - บมจ. บี.กริม เพาเวอร์ (โรงไฟฟ้า พลังงาน)",
    "EA.BK": "EA - บมจ. พลังงานบริสุทธิ์ (รถไฟฟ้า EV แบตเตอรี่ โรงไฟฟ้า)",
    "RATCH.BK": "RATCH - บมจ. ราช กรุ๊ป (โรงไฟฟ้า พลังงาน)",
    "EGCO.BK": "EGCO - บมจ. ผลิตไฟฟ้า (โรงไฟฟ้า พลังงาน)",
    "BPP.BK": "BPP - บมจ. บ้านปู เพาเวอร์ (โรงไฟฟ้า)",
    "BANPU.BK": "BANPU - บมจ. บ้านปู (ถ่านหิน ก๊าซ พลังงาน)",
    "ADVANC.BK": "ADVANC - บมจ. แอดวานซ์ อินโฟร์ เซอร์วิส (AIS เอไอเอส สื่อสาร มือถือ)",
    "TRUE.BK": "TRUE - บมจ. ทรู คอร์ปอเรชั่น (ทรู ดีแทค DTAC สื่อสาร มือถือ)",
    "INTUCH.BK": "INTUCH - บมจ. อินทัช โฮลดิ้งส์ (สื่อสาร โทรคมนาคม)",
    "JMART.BK": "JMART - บมจ. เจมาร์ท กรุ๊ป โฮลดิ้งส์ (มือถือ ค้าปลีก การเงิน)",
    "CPALL.BK": "CPALL - บมจ. ซีพี ออลล์ (เซเว่น 7-Eleven ค้าปลีก แม็คโคร)",
    "CPAXT.BK": "CPAXT - บมจ. ซีพี แอ็กซ์ตร้า (แม็คโคร Makro โลตัส Lotus ค้าส่ง)",
    "BJC.BK": "BJC - บมจ. เบอร์ลี่ ยุคเกอร์ (บิ๊กซี BigC ค้าปลีก บรรจุภัณฑ์)",
    "CRC.BK": "CRC - บมจ. เซ็นทรัล รีเทล คอร์ปอเรชั่น (ห้างเซ็นทรัล โรบินสัน ไทวัสดุ)",
    "HMPRO.BK": "HMPRO - บมจ. โฮม โปรดักส์ เซ็นเตอร์ (โฮมโปร วัสดุก่อสร้าง แต่งบ้าน)",
    "GLOBAL.BK": "GLOBAL - บมจ. สยามโกลบอลเฮ้าส์ (วัสดุก่อสร้าง แต่งบ้าน)",
    "DOHOME.BK": "DOHOME - บมจ. ดูโฮม (วัสดุก่อสร้าง แต่งบ้าน)",
    "COM7.BK": "COM7 - บมจ. คอมเซเว่น (บานาน่า BaNANA ไอที มือถือ Apple)",
    "AOT.BK": "AOT - บมจ. ท่าอากาศยานไทย (สนามบิน สุวรรณภูมิ ดอนเมือง ท่องเที่ยว)",
    "AAV.BK": "AAV - บมจ. เอเชีย เอวิเอชั่น (แอร์เอเชีย AirAsia สายการบิน)",
    "BA.BK": "BA - บมจ. การบินกรุงเทพ (บางกอกแอร์เวย์ส สายการบิน สนามบินสมุย)",
    "THAI.BK": "THAI - บมจ. การบินไทย (สายการบิน ท่องเที่ยว)",
    "BEM.BK": "BEM - บมจ. ทางด่วนและรถไฟฟ้ากรุงเทพ (รถไฟฟ้าใต้ดิน MRT ทางด่วน)",
    "BTS.BK": "BTS - บมจ. บีทีเอส กรุ๊ป โฮลดิ้งส์ (รถไฟฟ้า BTS ขนส่งมวลชน)",
    "BDMS.BK": "BDMS - บมจ. กรุงเทพดุสิตเวชการ (โรงพยาบาลกรุงเทพ พญาไท สมิติเวช)",
    "BH.BK": "BH - บมจ. โรงพยาบาลบำรุงราษฎร์ (โรงพยาบาล การแพทย์)",
    "BCH.BK": "BCH - บมจ. บางกอก เชน ฮอสปิทอล (โรงพยาบาลเกษมราษฎร์ ประกันสังคม)",
    "CHG.BK": "CHG - บมจ. โรงพยาบาลจุฬารัตน์ (โรงพยาบาล การแพทย์)",
    "PR9.BK": "PR9 - บมจ. โรงพยาบาลพระรามเก้า (โรงพยาบาล การแพทย์)",
    "SCB.BK": "SCB - บมจ. เอสซีบี เอกซ์ (ธนาคารไทยพาณิชย์ แบงก์ การเงิน)",
    "KBANK.BK": "KBANK - ธนาคารกสิกรไทย จำกัด (มหาชน) (แบงก์ การเงิน)",
    "KTB.BK": "KTB - ธนาคารกรุงไทย จำกัด (มหาชน) (แบงก์ รัฐวิสาหกิจ เป๋าตัง)",
    "BBL.BK": "BBL - ธนาคารกรุงเทพ จำกัด (มหาชน) (แบงก์ การเงิน)",
    "TTB.BK": "TTB - ธนาคารทหารไทยธนชาต จำกัด (มหาชน) (แบงก์ การเงิน)",
    "TISCO.BK": "TISCO - บมจ. ทิสโก้ไฟแนนเชียลกรุ๊ป (ธนาคารทิสโก้ หุ้นปันผลสูง)",
    "KKP.BK": "KKP - ธนาคารเกียรตินาคินภัทร จำกัด (มหาชน) (แบงก์ สินเชื่อรถ)",
    "TIDLOR.BK": "TIDLOR - บมจ. เงินติดล้อ (สินเชื่อ ทะเบียนรถ ประกัน)",
    "MTC.BK": "MTC - บมจ. เมืองไทย แคปปิตอล (สินเชื่อ ทะเบียนรถ)",
    "SAWAD.BK": "SAWAD - บมจ. ศรีสวัสดิ์ คอร์ปอเรชั่น (สินเชื่อ ทะเบียนรถ)",
    "JMT.BK": "JMT - บมจ. เจ เอ็ม ที เน็ทเวอร์ค เซอร์วิสเซ็ส (บริหารหนี้ ติดตามหนี้)",
    "BAM.BK": "BAM - บมจ. บริหารสินทรัพย์ กรุงเทพพาณิชย์ (บริหารหนี้ อสังหา)",
    "KTC.BK": "KTC - บมจ. บัตรกรุงไทย (บัตรเครดิต สินเชื่อบุคคล)",
    "AEONTS.BK": "AEONTS - บมจ. อิออน ธนสินทรัพย์ (บัตรเครดิต สินเชื่อ)",
    "TLI.BK": "TLI - บมจ. ไทยประกันชีวิต (ประกันชีวิต การเงิน)",
    "BLA.BK": "BLA - บมจ. กรุงเทพประกันชีวิต (ประกันชีวิต การเงิน)",
    "DELTA.BK": "DELTA - บมจ. เดลต้า อีเลคโทรนิคส์ (อิเล็กทรอนิกส์ AI Data Center EV)",
    "KCE.BK": "KCE - บมจ. เคซีอี อีเลคโทรนิคส์ (แผ่นวงจรพิมพ์ อิเล็กทรอนิกส์ ยานยนต์)",
    "HANA.BK": "HANA - บมจ. ฮานา ไมโครอิเล็คโทรนิคส (อิเล็กทรอนิกส์ ชิป)",
    "CCET.BK": "CCET - บมจ. แคล-คอมพ์ อีเล็คโทรนิคส์ (อิเล็กทรอนิกส์ โรงงาน)",
    "CPN.BK": "CPN - บมจ. เซ็นทรัลพัฒนา (ห้างสรรพสินค้า เซ็นทรัล อสังหาริมทรัพย์)",
    "WHA.BK": "WHA - บมจ. ดับบลิวเอชเอ คอร์ปอเรชั่น (นิคมอุตสาหกรรม โลจิสติกส์ Data Center)",
    "AMATA.BK": "AMATA - บมจ. อมตะ คอร์ปอเรชัน (นิคมอุตสาหกรรม โรงงาน)",
    "LH.BK": "LH - บมจ. แลนด์แอนด์เฮ้าส์ (บ้าน อสังหาริมทรัพย์)",
    "AP.BK": "AP - บมจ. เอพี (ไทยแลนด์) (บ้าน คอนโด อสังหาริมทรัพย์)",
    "SPALI.BK": "SPALI - บมจ. ศุภาลัย (บ้าน คอนโด อสังหาริมทรัพย์)",
    "SIRI.BK": "SIRI - บมจ. แสนสิริ (บ้าน คอนโด อสังหาริมทรัพย์)",
    "ORI.BK": "ORI - บมจ. ออริจิ้น พร็อพเพอร์ตี้ (คอนโด อสังหาริมทรัพย์)",
    "AWC.BK": "AWC - บมจ. แอสเสท เวิรด์ คอร์ป (โรงแรม อสังหา เอเชียทีค)",
    "SCC.BK": "SCC - บมจ. ปูนซิเมนต์ไทย (ปูนซีเมนต์ วัสดุก่อสร้าง ปิโตรเคมี)",
    "SCGP.BK": "SCGP - บมจ. เอสซีจี แพคเกจจิ้ง (บรรจุภัณฑ์ กระดาษ)",
    "SCCC.BK": "SCCC - บมจ. ปูนซีเมนต์นครหลวง (ปูนอินทรี วัสดุก่อสร้าง)",
    "CK.BK": "CK - บมจ. ช.การช่าง (รับเหมาก่อสร้าง โครงสร้างพื้นฐาน)",
    "STEC.BK": "STEC - บมจ. ซิโน-ไทย เอ็นจีเนียริ่ง แอนด์ คอนสตรัคชั่น (รับเหมาก่อสร้าง)",
    "CPF.BK": "CPF - บมจ. เจริญโภคภัณฑ์อาหาร (อาหาร เกษตร หมู ไก่)",
    "TU.BK": "TU - บมจ. ไทยยูเนี่ยน กรุ๊ป (อาหารทะเล ทูน่า ส่งออก)",
    "BTG.BK": "BTG - บมจ. เบทาโกร (อาหาร หมู ไก่ เกษตร)",
    "TFG.BK": "TFG - บมจ. ไทยฟู้ดส์ กรุ๊ป (ไก่ หมู อาหาร)",
    "OSP.BK": "OSP - บมจ. โอสถสภา (เครื่องดื่มชูกำลัง M-150 สินค้าอุปโภค)",
    "CBG.BK": "CBG - บมจ. คาราบาวกรุ๊ป (เครื่องดื่มชูกำลัง คาราบาวแดง)",
    "ICHI.BK": "ICHI - บมจ. อิชิตัน กรุ๊ป (ชาเขียว เครื่องดื่ม)",
    "SAPPE.BK": "SAPPE - บมจ. เซ็ปเป้ (เครื่องดื่ม น้ำผลไม้ ส่งออก)",
    "MINT.BK": "MINT - บมจ. ไมเนอร์ อินเตอร์เนชั่นแนล (โรงแรม อาหาร เดอะพิซซ่า)",
    "CENTEL.BK": "CENTEL - บมจ. โรงแรมเซ็นทรัลพลาซา (โรงแรม อาหาร KFC)",
    "ERW.BK": "ERW - บมจ. ดิ เอราวัณ กรุ๊ป (โรงแรม ฮ็อปอินน์ ท่องเที่ยว)",
    "M.BK": "M - บมจ. เอ็มเค เรสโตรองต์ กรุ๊ป (สุกี้ MK อาหาร)",
    "PLANB.BK": "PLANB - บมจ. แพลน บี มีเดีย (สื่อโฆษณา ป้ายโฆษณา)",
    "VGI.BK": "VGI - บมจ. วีจีไอ (สื่อโฆษณา รถไฟฟ้า)",
    "MAJOR.BK": "MAJOR - บมจ. เมเจอร์ ซีนีเพล็กซ์ กรุ้ป (โรงภาพยนตร์ หนัง)",
    "STGT.BK": "STGT - บมจ. ศรีตรังโกลฟส์ (ถุงมือยาง การแพทย์)",
    "STA.BK": "STA - บมจ. ศรีตรังแอโกรอินดัสทรี (ยางพารา เกษตร)",
    "RCL.BK": "RCL - บมจ. อาร์ ซี แอล (เดินเรือ ขนส่งทางทะเล)",
    "PSL.BK": "PSL - บมจ. พรีเชียส ชิพปิ้ง (เดินเรือ เทกอง)"
}

# หุ้นไทยแนะนำ 10 ตัว แบ่งตามกรอบเวลาถือครอง
RECOMMENDED_STOCKS = {
    "10 ปี (เน้นปันผลแกร่ง & ถือยาวกินกระแสเงินสด)": [
        ("TISCO.BK", "TISCO - ปันผลสูงสม่ำเสมอ"),
        ("PTT.BK", "PTT - พลังงานแห่งชาติ ปันผลเด่น"),
        ("ADVANC.BK", "ADVANC - ผู้นำสื่อสาร กระแสเงินสดแกร่ง"),
        ("BBL.BK", "BBL - ธนาคารใหญ่ ฐานทุนมั่นคง"),
        ("SCB.BK", "SCB - แบงก์ปันผลสูง จ่ายสม่ำเสมอ"),
        ("PTTEP.BK", "PTTEP - พลังงานต้นน้ำ ปันผลดี"),
        ("HMPRO.BK", "HMPRO - ค้าปลีกแต่งบ้าน กำไรสม่ำเสมอ"),
        ("BDMS.BK", "BDMS - เครือโรงพยาบาลเอกชนอันดับ 1"),
        ("CPN.BK", "CPN - ศูนย์การค้า ค่าเช่ามั่นคง"),
        ("TTB.BK", "TTB - แบงก์ปรับโครงสร้าง ปันผลโต")
    ],
    "5 ปี (เน้นเติบโตระยะกลาง-ยาว & เมกะเทรนด์)": [
        ("CPALL.BK", "CPALL - ค้าปลีก 7-Eleven ครอบคลุมทั่วไทย"),
        ("GULF.BK", "GULF - โรงไฟฟ้า & โครงสร้างพื้นฐานดิจิทัล"),
        ("AOT.BK", "AOT - ผูกขาดสนามบินหลักของประเทศ"),
        ("BH.BK", "BH - โรงพยาบาลระดับพรีเมียม ต่างชาตินิยม"),
        ("WHA.BK", "WHA - นิคมอุตสาหกรรม รับย้ายฐานผลิต/Data Center"),
        ("DELTA.BK", "DELTA - ชิ้นส่วนอิเล็กทรอนิกส์ AI & EV"),
        ("KBANK.BK", "KBANK - ธนาคารชั้นนำ ดิจิทัลแบงก์กิ้ง"),
        ("KTB.BK", "KTB - แบงก์รัฐ เชื่อมต่อระบบดิจิทัลภาครัฐ"),
        ("BEM.BK", "BEM - รถไฟฟ้าใต้ดินและทางด่วน"),
        ("MINT.BK", "MINT - โรงแรมและอาหารระดับโลก")
    ],
    "3 ปี (เน้นฟื้นตัวตามเศรษฐกิจ & ขยายกำไร)": [
        ("CRC.BK", "CRC - ห้างสรรพสินค้าและค้าปลีกฟื้นตัว"),
        ("TRUE.BK", "TRUE - ควบรวมกิจการ ลดต้นทุน กำไรฟื้น"),
        ("AMATA.BK", "AMATA - นิคมอุตสาหกรรม ยอดขายที่ดินโต"),
        ("TIDLOR.BK", "TIDLOR - สินเชื่อทะเบียนรถและนายหน้าประกัน"),
        ("MTC.BK", "MTC - ผู้นำสินเชื่อรายย่อย สาขาทั่วประเทศ"),
        ("BJC.BK", "BJC - ค้าปลีก BigC และบรรจุภัณฑ์"),
        ("CPF.BK", "CPF - อาหารและปศุสัตว์ วัฏจักรราคาฟื้น"),
        ("TU.BK", "TU - ส่งออกอาหารทะเล ธุรกิจสัตว์เลี้ยงโต"),
        ("BCH.BK", "BCH - โรงพยาบาลกลุ่มประกันสังคมขยายตัว"),
        ("GPSC.BK", "GPSC - โรงไฟฟ้า ได้ประโยชน์ต้นทุนก๊าซลดลง")
    ],
    "1 ปี (เน้นรอบเก็งกำไรพื้นฐาน & หุ้นราคาถูก)": [
        ("TOP.BK", "TOP - โรงกลั่น P/E ต่ำ รอส่วนต่างค่าการกลั่น"),
        ("BCP.BK", "BCP - โรงกลั่นและปั๊มน้ำมัน P/BV ต่ำ"),
        ("KCE.BK", "KCE - อิเล็กทรอนิกส์ รอบฟื้นตัวตามยอดส่งออก"),
        ("HANA.BK", "HANA - ชิ้นส่วนอิเล็กทรอนิกส์ เล่นรอบตามอุตสาหกรรม"),
        ("ERW.BK", "ERW - โรงแรมในไทย รับไฮซีซั่นท่องเที่ยว"),
        ("OR.BK", "OR - ปั๊มน้ำมันและคาเฟ่อเมซอน รับท่องเที่ยว"),
        ("OSP.BK", "OSP - เครื่องดื่มชูกำลัง ชิงส่วนแบ่งตลาด"),
        ("SCC.BK", "SCC - ปูนซีเมนต์และปิโตรเคมี รอวัฏจักรฟื้น"),
        ("BTS.BK", "BTS - รถไฟฟ้า รอความชัดเจนสัมปทานและหนี้"),
        ("SCB.BK", "SCB - ดักรับปันผลรอบปี Yield สูง")
    ]
}

def format_ticker(raw_input):
    """จัดการแปลงชื่อย่อหุ้นให้ถูกต้องอัตโนมัติ"""
    clean = raw_input.strip().upper()
    if not clean:
        return ""
    # ถ้ามีอยู่ในฐานข้อมูลหุ้นไทย ให้คืนค่าพร้อม .BK
    if f"{clean}.BK" in THAI_STOCKS_DB:
        return f"{clean}.BK"
    return clean

def analyze_stock(ticker_symbol):
    with st.spinner(f"กำลังดึงข้อมูลและวิเคราะห์หุ้น {ticker_symbol}..."):
        stock = yf.Ticker(ticker_symbol)
        hist = stock.history(period="1y")
        
        try:
            info = stock.info
        except Exception:
            info = {}

        # ตรวจสอบว่ามีข้อมูลราคาจาก info หรือ hist อย่างใดอย่างหนึ่งหรือไม่
        price = info.get('currentPrice') or info.get('regularMarketPrice')
        if price is None and not hist.empty:
            price = float(hist['Close'].iloc[-1])

        if price is None:
            # ลองเติม .BK อัตโนมัติเผื่อผู้ใช้พิมพ์ชื่อย่อหุ้นไทยที่ไม่อยู่ในลิสต์โดยไม่ใส่ .BK
            if not ticker_symbol.endswith(".BK"):
                alt_ticker = f"{ticker_symbol}.BK"
                alt_stock = yf.Ticker(alt_ticker)
                alt_hist = alt_stock.history(period="1y")
                if not alt_hist.empty:
                    analyze_stock(alt_ticker)
                    return
            st.error(f"❌ ไม่พบข้อมูลหุ้น '{ticker_symbol}' กรุณาตรวจสอบตัวสะกด (หากเป็นหุ้นไทยให้เติม .BK เช่น PTT.BK หรือหุ้นอเมริกา เช่น AAPL)")
            return

        name = info.get('longName') or THAI_STOCKS_DB.get(ticker_symbol, ticker_symbol)
        sector = info.get('sector', 'ไม่ระบุกลุ่มอุตสาหกรรม')
        currency = info.get('currency', 'THB' if ticker_symbol.endswith('.BK') else 'USD')

        pe = info.get('trailingPE')
        pbv = info.get('priceToBook')
        roe = info.get('returnOnEquity')
        npm = info.get('profitMargins')
        rev_growth = info.get('revenueGrowth')
        earn_growth = info.get('earningsGrowth')
        de_ratio = info.get('debtToEquity')
        current_ratio = info.get('currentRatio')
        div_yield = info.get('dividendYield')
        beta = info.get('beta')

        score = 0
        max_score = 0
        details = []

        # 1. Valuation (25 คะแนน)
        if pe is not None:
            max_score += 15
            if 0 < pe <= 15:
                score += 15
                details.append(f"✅ **P/E = {pe:.2f} เท่า** (ราคาถูก คืนทุนเร็ว)")
            elif 15 < pe <= 25:
                score += 10
                details.append(f"⚠️ **P/E = {pe:.2f} เท่า** (ราคาเหมาะสมปานกลาง)")
            else:
                score += 3
                details.append(f"❌ **P/E = {pe:.2f} เท่า** (ราคาค่อนข้างแพง หรือขาดทุน)")
        else:
            details.append("➖ **P/E = ไม่มีข้อมูล** (อาจขาดทุนสุทธิ)")

        if pbv is not None:
            max_score += 10
            if pbv <= 1.5:
                score += 10
                details.append(f"✅ **P/BV = {pbv:.2f} เท่า** (ราคาไม่แพงเมื่อเทียบมูลค่าบัญชี)")
            elif pbv <= 3.0:
                score += 6
                details.append(f"⚠️ **P/BV = {pbv:.2f} เท่า** (สูงกว่ามูลค่าบัญชีปานกลาง)")
            else:
                score += 2
                details.append(f"❌ **P/BV = {pbv:.2f} เท่า** (ราคาสูงกว่ามูลค่าบัญชีมาก)")

        # 2. Profitability (25 คะแนน)
        if roe is not None:
            max_score += 15
            roe_pct = roe * 100
            if roe_pct >= 15:
                score += 15
                details.append(f"✅ **ROE = {roe_pct:.2f}%** (สร้างผลตอบแทนผู้ถือหุ้นได้ยอดเยี่ยม)")
            elif roe_pct >= 8:
                score += 9
                details.append(f"⚠️ **ROE = {roe_pct:.2f}%** (สร้างผลตอบแทนระดับปานกลาง)")
            else:
                score += 2
                details.append(f"❌ **ROE = {roe_pct:.2f}%** (ประสิทธิภาพการทำกำไรต่ำ)")

        if npm is not None:
            max_score += 10
            npm_pct = npm * 100
            if npm_pct >= 15:
                score += 10
                details.append(f"✅ **Net Profit Margin = {npm_pct:.2f}%** (อัตรากำไรสุทธิสูง)")
            elif npm_pct >= 5:
                score += 6
                details.append(f"⚠️ **Net Profit Margin = {npm_pct:.2f}%** (อัตรากำไรปานกลาง)")
            else:
                score += 2
                details.append(f"❌ **Net Profit Margin = {npm_pct:.2f}%** (อัตรากำไรบางมาก)")

        # 3. Growth (20 คะแนน)
        if rev_growth is not None:
            max_score += 10
            rg_pct = rev_growth * 100
            if rg_pct >= 10:
                score += 10
                details.append(f"✅ **Revenue Growth = {rg_pct:.2f}%** (รายได้เติบโตโดดเด่น)")
            elif rg_pct > 0:
                score += 6
                details.append(f"⚠️ **Revenue Growth = {rg_pct:.2f}%** (รายได้เติบโตช้า)")
            else:
                score += 1
                details.append(f"❌ **Revenue Growth = {rg_pct:.2f}%** (รายได้หดตัว)")

        if earn_growth is not None:
            max_score += 10
            eg_pct = earn_growth * 100
            if eg_pct >= 15:
                score += 10
                details.append(f"✅ **Earnings Growth = {eg_pct:.2f}%** (กำไรเติบโตก้าวกระโดด)")
            elif eg_pct > 0:
                score += 6
                details.append(f"⚠️ **Earnings Growth = {eg_pct:.2f}%** (กำไรเติบโตเล็กน้อย)")
            else:
                score += 1
                details.append(f"❌ **Earnings Growth = {eg_pct:.2f}%** (กำไรลดลง)")

        # 4. Financial Health (20 คะแนน)
        if de_ratio is not None:
            max_score += 10
            de = de_ratio / 100
            if sector == 'Financial Services':
                score += 8
                details.append(f"ℹ️ **D/E Ratio = {de:.2f} เท่า** (กลุ่มการเงินมีหนี้สูงตามธรรมชาติธุรกิจ)")
            elif de <= 1.0:
                score += 10
                details.append(f"✅ **D/E Ratio = {de:.2f} เท่า** (หนี้สินต่ำ ฐานะการเงินปลอดภัย)")
            elif de <= 2.0:
                score += 5
                details.append(f"⚠️ **D/E Ratio = {de:.2f} เท่า** (หนี้สินปานกลาง)")
            else:
                score += 1
                details.append(f"❌ **D/E Ratio = {de:.2f} เท่า** (หนี้สินสูง เสี่ยงดอกเบี้ยจ่าย)")

        if current_ratio is not None:
            max_score += 10
            if current_ratio >= 1.5:
                score += 10
                details.append(f"✅ **Current Ratio = {current_ratio:.2f} เท่า** (สภาพคล่องระยะสั้นดีมาก)")
            elif current_ratio >= 1.0:
                score += 6
                details.append(f"⚠️ **Current Ratio = {current_ratio:.2f} เท่า** (สภาพคล่องพอใช้)")
            else:
                score += 2
                details.append(f"❌ **Current Ratio = {current_ratio:.2f} เท่า** (สภาพคล่องตึงตัว)")

        # 5. Dividend (10 คะแนน)
        div_pct = (div_yield * 100) if div_yield else 0
        max_score += 10
        if div_pct >= 4.0:
            score += 10
            details.append(f"✅ **Dividend Yield = {div_pct:.2f}%** (ปันผลสูง จ่ายสม่ำเสมอ)")
        elif div_pct >= 2.0:
            score += 6
            details.append(f"⚠️ **Dividend Yield = {div_pct:.2f}%** (ปันผลระดับปานกลาง)")
        else:
            score += 3
            details.append(f"ℹ️ **Dividend Yield = {div_pct:.2f}%** (เน้นนำกำไรไปขยายธุรกิจมากกว่าปันผล)")

        final_score = (score / max_score * 100) if max_score > 0 else 0

        if final_score >= 75:
            verdict = "🌟 น่าลงทุนมาก (พื้นฐานแกร่ง ราคาเหมาะสม)"
        elif final_score >= 55:
            verdict = "👍 น่าลงทุนปานกลาง (ทยอยสะสมเมื่อราคาย่อตัว)"
        elif final_score >= 40:
            verdict = "⚖️ ควรชะลอ/รอดูงบการเงิน (มีจุดที่ต้องระวัง)"
        else:
            verdict = "🚫 ไม่แนะนำให้ลงทุนระยะยาว (พื้นฐานอ่อนแอหรือราคาแพงเกินไป)"

        rg_val = (rev_growth * 100) if rev_growth else 0
        eg_val = (earn_growth * 100) if earn_growth else 0
        beta_val = beta if beta else 1.0

        if eg_val >= 15 and rg_val >= 10:
            horizon = "3 - 5 ปีขึ้นไป (หุ้นเติบโตสูง: ต้องให้เวลาธุรกิจขยายตัวเต็มที่)"
        elif div_pct >= 4.5 and beta_val < 1.0:
            horizon = "5 - 10 ปีขึ้นไป (หุ้นปันผล/ตั้งรับ: ถือยาวเพื่อกินกระแสเงินสด)"
        elif pe is not None and pe < 12 and eg_val <= 5:
            horizon = "1 - 2 ปี (หุ้นคุณค่าราคาถูก: ถือรอราคาสะท้อนมูลค่าที่แท้จริง)"
        else:
            horizon = "2 - 3 ปี (ถือระยะกลาง: ติดตามผลประกอบการรายไตรมาส)"

        st.divider()
        st.subheader(f"📊 {name} ({ticker_symbol})")
        col1, col2, col3 = st.columns(3)
        col1.metric("ราคาปัจจุบัน", f"{price:,.2f} {currency}")
        col2.metric("คะแนนรวม", f"{final_score:.1f} / 100")
        col3.metric("กลุ่มธุรกิจ", sector)

        st.success(f"**สรุปความน่าลงทุน:** {verdict}")
        st.info(f"**⏳ ระยะเวลาถือครองที่แนะนำ:** {horizon}")

        st.write("### 📋 รายละเอียดปัจจัยพื้นฐานแยกตามข้อ")
        for item in details:
            st.markdown(f"- {item}")

        if not hist.empty:
            st.write("### 📈 กราฟราคาหุ้นย้อนหลัง 1 ปี")
            st.line_chart(hist['Close'])

# --- ส่วนแสดงผลหน้าเว็บหลัก ---
st.title("📈 ระบบวิเคราะห์ปัจจัยพื้นฐานหุ้นอัตโนมัติ")

if 'selected_ticker' not in st.session_state:
    st.session_state.selected_ticker = "PTT.BK"

# ส่วนที่ 1: ระบบค้นหา 2 รูปแบบ (ค้นหาจากชื่อบริษัทภาษาไทย + พิมพ์ชื่อย่ออิสระ)
st.subheader("🔍 1. ค้นหาหุ้น (พิมพ์ชื่อบริษัทภาษาไทย / คำใกล้เคียง / ชื่อย่อหุ้น)")

search_query = st.text_input(
    "พิมพ์คำค้นหาที่นี่ (เช่น ปตท, โรงพยาบาล, ธนาคาร, เซเว่น, โรงไฟฟ้า, สนามบิน, หรือชื่อย่อหุ้น):",
    placeholder="พิมพ์คำค้นหา..."
).strip()

if search_query:
    # กรองรายชื่อหุ้นที่ตรงกับคำค้นหา (ไม่สนตัวพิมพ์เล็ก-ใหญ่)
    matched_items = [
        (ticker, label) for ticker, label in THAI_STOCKS_DB.items()
        if search_query.lower() in label.lower() or search_query.lower() in ticker.lower()
    ]
    
    if matched_items:
        st.write(f"🎯 พบหุ้นที่ตรงกับคำค้นหา **{len(matched_items)}** รายการ (คลิกปุ่มเพื่อวิเคราะห์):")
        cols_match = st.columns(2)
        for idx, (m_ticker, m_label) in enumerate(matched_items):
            with cols_match[idx % 2]:
                if st.button(f"🔎 {m_label}", key=f"match_{m_ticker}", use_container_width=True):
                    st.session_state.selected_ticker = m_ticker
    else:
        st.info(f"ไม่พบ '{search_query}' ในรายการหุ้นไทยยอดนิยม สามารถกดปุ่มด้านล่างเพื่อค้นหาชื่อย่อ '{search_query.upper()}' จากตลาดหลักทรัพย์โดยตรงได้ครับ")

    # ปุ่มสำหรับกดค้นหาชื่อย่อหุ้นโดยตรง (รองรับทั้งหุ้นไทยที่ไม่ต้องใส่ .BK และหุ้นต่างประเทศ)
    direct_ticker = format_ticker(search_query)
    if st.button(f"🚀 ค้นหาและวิเคราะห์ชื่อย่อหุ้น '{direct_ticker}' โดยตรง", type="primary"):
        st.session_state.selected_ticker = direct_ticker

st.divider()

# ส่วนที่ 2: เมนูหุ้นไทยแนะนำ 10 ตัว แยกตามระยะเวลา 10, 5, 3, 1 ปี
st.subheader("🏆 2. หุ้นไทยแนะนำ 10 ตัว แยกตามระยะเวลาการลงทุน (กดเพื่อดูผลวิเคราะห์)")

tabs = st.tabs(list(RECOMMENDED_STOCKS.keys()))

for tab, (period_name, stock_list) in zip(tabs, RECOMMENDED_STOCKS.items()):
    with tab:
        cols = st.columns(2)
        for idx, (ticker, desc) in enumerate(stock_list):
            with cols[idx % 2]:
                if st.button(f"📌 {desc}", key=f"{period_name}_{ticker}", use_container_width=True):
                    st.session_state.selected_ticker = ticker

# แสดงผลการวิเคราะห์ของหุ้นที่ถูกเลือก
if st.session_state.selected_ticker:
    analyze_stock(st.session_state.selected_ticker)
