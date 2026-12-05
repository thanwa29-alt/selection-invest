import streamlit as st
import yfinance as yf

st.set_page_config(page_title="ระบบวิเคราะห์หุ้นอัตโนมัติ", page_icon="📈", layout="wide")

# ฐานข้อมูลรายชื่อหุ้นไทยยอดนิยม (ชื่อย่อ: ชื่อบริษัทและคำค้นหาใกล้เคียง)
THAI_STOCKS_DB = {
    "PTT.BK": "PTT - บมจ. ปตท. (พลังงาน น้ำมัน ก๊าซธรรมชาติ)",
    "PTTEP.BK": "PTTEP - บมจ. ปตท. สำรวจและผลิตปิโตรเลียม (น้ำมัน พลังงาน)",
    "TOP.BK": "TOP - บมจ. ไทยออยล์ (โรงกลั่น น้ำมัน)",
    "BCP.BK": "BCP - บมจ. บางจาก คอร์ปอเรชั่น (โรงกลั่น ปั๊มน้ำมัน พลังงาน)",
    "GULF.BK": "GULF - บมจ. กัลฟ์ เอ็นเนอร์จี ดีเวลลอปเมนท์ (โรงไฟฟ้า พลังงาน โครงสร้างพื้นฐาน)",
    "GPSC.BK": "GPSC - บมจ. โกลบอล เพาเวอร์ ซินเนอร์ยี่ (โรงไฟฟ้า แบตเตอรี่)",
    "ADVANC.BK": "ADVANC - บมจ. แอดวานซ์ อินโฟร์ เซอร์วิส (AIS เอไอเอส สื่อสาร มือถือ)",
    "TRUE.BK": "TRUE - บมจ. ทรู คอร์ปอเรชั่น (ทรู ดีแทค สื่อสาร มือถือ)",
    "CPALL.BK": "CPALL - บมจ. ซีพี ออลล์ (เซเว่น 7-Eleven ค้าปลีก แม็คโคร)",
    "BJC.BK": "BJC - บมจ. เบอร์ลี่ ยุคเกอร์ (บิ๊กซี BigC ค้าปลีก บรรจุภัณฑ์)",
    "CRC.BK": "CRC - บมจ. เซ็นทรัล รีเทล คอร์ปอเรชั่น (ห้างเซ็นทรัล ค้าปลีก)",
    "HMPRO.BK": "HMPRO - บมจ. โฮม โปรดักส์ เซ็นเตอร์ (โฮมโปร วัสดุก่อสร้าง แต่งบ้าน)",
    "AOT.BK": "AOT - บมจ. ท่าอากาศยานไทย (สนามบิน สุวรรณภูมิ ท่องเที่ยว การบิน)",
    "BDMS.BK": "BDMS - บมจ. กรุงเทพดุสิตเวชการ (โรงพยาบาลกรุงเทพ พญาไท สมิติเวช)",
    "BH.BK": "BH - บมจ. โรงพยาบาลบำรุงราษฎร์ (โรงพยาบาล การแพทย์)",
    "BCH.BK": "BCH - บมจ. บางกอก เชน ฮอสปิทอล (โรงพยาบาลเกษมราษฎร์)",
    "SCB.BK": "SCB - บมจ. เอสซีบี เอกซ์ (ธนาคารไทยพาณิชย์ แบงก์ การเงิน)",
    "KBANK.BK": "KBANK - ธนาคารกสิกรไทย จำกัด (มหาชน) (แบงก์ การเงิน)",
    "KTB.BK": "KTB - ธนาคารกรุงไทย จำกัด (มหาชน) (แบงก์ รัฐวิสาหกิจ)",
    "BBL.BK": "BBL - ธนาคารกรุงเทพ จำกัด (มหาชน) (แบงก์ การเงิน)",
    "TTB.BK": "TTB - ธนาคารทหารไทยธนชาต จำกัด (มหาชน) (แบงก์ การเงิน)",
    "TISCO.BK": "TISCO - บมจ. ทิสโก้ไฟแนนเชียลกรุ๊ป (ธนาคารทิสโก้ หุ้นปันผลสูง)",
    "TIDLOR.BK": "TIDLOR - บมจ. เงินติดล้อ (สินเชื่อ ทะเบียนรถ ประกัน)",
    "MTC.BK": "MTC - บมจ. เมืองไทย แคปปิตอล (สินเชื่อ ทะเบียนรถ)",
    "DELTA.BK": "DELTA - บมจ. เดลต้า อีเลคโทรนิคส์ (อิเล็กทรอนิกส์ AI Data Center EV)",
    "KCE.BK": "KCE - บมจ. เคซีอี อีเลคโทรนิคส์ (แผ่นวงจรพิมพ์ อิเล็กทรอนิกส์ ยานยนต์)",
    "HANA.BK": "HANA - บมจ. ฮานา ไมโครอิเล็คโทรนิคส (อิเล็กทรอนิกส์ ชิป)",
    "CPN.BK": "CPN - บมจ. เซ็นทรัลพัฒนา (ห้างสรรพสินค้า อสังหาริมทรัพย์)",
    "WHA.BK": "WHA - บมจ. ดับบลิวเอชเอ คอร์ปอเรชั่น (นิคมอุตสาหกรรม โลจิสติกส์ Data Center)",
    "AMATA.BK": "AMATA - บมจ. อมตะ คอร์ปอเรชัน (นิคมอุตสาหกรรม โรงงาน)",
    "SCC.BK": "SCC - บมจ. ปูนซิเมนต์ไทย (ปูนซีเมนต์ วัสดุก่อสร้าง ปิโตรเคมี)",
    "CPF.BK": "CPF - บมจ. เจริญโภคภัณฑ์อาหาร (อาหาร เกษตร หมู ไก่)",
    "TU.BK": "TU - บมจ. ไทยยูเนี่ยน กรุ๊ป (อาหารทะเล ทูน่า ส่งออก)",
    "OSP.BK": "OSP - บมจ. โอสถสภา (เครื่องดื่มชูกำลัง M-150 สินค้าอุปโภค)",
    "MINT.BK": "MINT - บมจ. ไมเนอร์ อินเตอร์เนชั่นแนล (โรงแรม อาหาร ท่องเที่ยว)",
    "ERW.BK": "ERW - บมจ. ดิ เอราวัณ กรุ๊ป (โรงแรม ท่องเที่ยว)",
    "THAI.BK": "THAI - บมจ. การบินไทย (สายการบิน ท่องเที่ยว)",
    "BTS.BK": "BTS - บมจ. บีทีเอส กรุ๊ป โฮลดิ้งส์ (รถไฟฟ้า ขนส่งมวลชน)",
    "BEM.BK": "BEM - บมจ. ทางด่วนและรถไฟฟ้ากรุงเทพ (รถไฟฟ้าใต้ดิน ทางด่วน)"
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
        ("THAI.BK", "THAI - การบินไทย ฟื้นฟูกิจการและเส้นทางบิน"),
        ("OSP.BK", "OSP - เครื่องดื่มชูกำลัง ชิงส่วนแบ่งตลาด"),
        ("SCC.BK", "SCC - ปูนซีเมนต์และปิโตรเคมี รอวัฏจักรฟื้น"),
        ("BTS.BK", "BTS - รถไฟฟ้า รอความชัดเจนสัมปทานและหนี้"),
        ("SCB.BK", "SCB - ดักรับปันผลรอบปี Yield สูง")
    ]
}

# ฟังก์ชันวิเคราะห์หุ้น
def analyze_stock(ticker_symbol):
    with st.spinner(f"กำลังดึงข้อมูลและวิเคราะห์หุ้น {ticker_symbol}..."):
        stock = yf.Ticker(ticker_symbol)
        info = stock.info

        if not info or ('regularMarketPrice' not in info and 'currentPrice' not in info):
            st.error(f"❌ ไม่พบข้อมูลหุ้น '{ticker_symbol}' (หากเป็นหุ้นไทย กรุณาเติม .BK ต่อท้าย เช่น PTT.BK)")
            return

        name = info.get('longName', ticker_symbol)
        sector = info.get('sector', 'ไม่ระบุกลุ่มอุตสาหกรรม')
        price = info.get('currentPrice') or info.get('regularMarketPrice', 0)
        currency = info.get('currency', '')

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

        # แสดงกราฟราคาหุ้นย้อนหลัง 1 ปี
        hist = stock.history(period="1y")
        if not hist.empty:
            st.write("### 📈 กราฟราคาหุ้นย้อนหลัง 1 ปี")
            st.line_chart(hist['Close'])

# --- ส่วนแสดงผลหน้าเว็บหลัก ---
st.title("📈 ระบบวิเคราะห์ปัจจัยพื้นฐานหุ้นอัตโนมัติ")

# เก็บค่าหุ้นที่ถูกเลือกใน Session State
if 'selected_ticker' not in st.session_state:
    st.session_state.selected_ticker = "PTT.BK"

# ส่วนที่ 1: ค้นหาหุ้นแบบ Autocomplete พิมพ์ชื่อบริษัทหรือคำใกล้เคียง
st.subheader("🔍 1. ค้นหาหุ้นจากชื่อบริษัท หรือ ชื่อย่อหุ้น")
col_search1, col_search2 = st.columns([3, 2])

with col_search1:
    search_options = list(THAI_STOCKS_DB.values())
    selected_label = st.selectbox(
        "พิมพ์คำค้นหา (เช่น ปตท, เซเว่น, ธนาคาร, โรงพยาบาล, สนามบิน, DELTA):",
        options=search_options,
        index=0
    )
    # แปลงชื่อที่เลือกกลับเป็น Ticker (เช่น "PTT - บมจ. ปตท..." -> "PTT.BK")
    ticker_from_box = selected_label.split(" - ")[0].strip() + ".BK"

with col_search2:
    custom_ticker = st.text_input(
        "หรือพิมพ์ชื่อย่อหุ้นอื่นๆ เอง (เช่น AAPL, NVDA, SCB.BK):",
        value=""
    ).strip().upper()

if st.button("🚀 วิเคราะห์หุ้นที่ค้นหา", type="primary"):
    st.session_state.selected_ticker = custom_ticker if custom_ticker else ticker_from_box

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
