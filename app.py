%%writefile app.py
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="ระบบวิเคราะห์และแนะนำหุ้นอัจฉริยะ", layout="centered")
st.title("📈 ระบบวิเคราะห์และแนะนำหุ้นอัจฉริยะ")

# --- 1. ฐานข้อมูลชื่อหุ้นยอดนิยมสำหรับการค้นหา (Autocomplete Database) ---
STOCK_DATABASE = [
    # หุ้นไทย (Thai Stocks)
    {"name": "PTT - ปตท. (พลังงาน)", "ticker": "PTT.BK"},
    {"name": "CPALL - ซีพี ออลล์ (ร้านค้าสะดวกซื้อ 7-Eleven)", "ticker": "CPALL.BK"},
    {"name": "AOT - ท่าอากาศยานไทย (ขนส่ง)", "ticker": "AOT.BK"},
    {"name": "BDMS - กรุงเทพดุสิตเวชการ (การแพทย์)", "ticker": "BDMS.BK"},
    {"name": "ADVANC - แอดวานซ์ อินโฟร์ เซอร์วิส (สื่อสาร)", "ticker": "ADVANC.BK"},
    {"name": "KBANK - ธนาคารกสิกรไทย (ธนาคาร)", "ticker": "KBANK.BK"},
    {"name": "SCB - เอสซีบี เอกซ์ (ธนาคาร)", "ticker": "SCB.BK"},
    {"name": "GULF - กัลฟ์ เอ็นเนอร์จี ดีเวลลอปเมนท์ (โรงไฟฟ้า)", "ticker": "GULF.BK"},
    {"name": "SCC - ปูนซิเมนต์ไทย (วัสดุก่อสร้าง)", "ticker": "SCC.BK"},
    {"name": "CPN - เซ็นทรัลพัฒนา (อสังหาริมทรัพย์)", "ticker": "CPN.BK"},
    # หุ้นโลก (Global Stocks)
    {"name": "Apple - แอปเปิ้ล (เทคโนโลยี)", "ticker": "AAPL"},
    {"name": "Microsoft - ไมโครซอฟท์ (ซอฟต์แวร์)", "ticker": "MSFT"},
    {"name": "NVIDIA - เอ็นวิเดีย (เซมิคอนดักเตอร์/AI)", "ticker": "NVDA"},
    {"name": "Alphabet (Google) - กูเกิล (เทคโนโลยี/โฆษณา)", "ticker": "GOOGL"},
    {"name": "Amazon - อเมซอน (อีคอมเมิร์ซ/คลาวด์)", "ticker": "AMZN"},
    {"name": "Meta (Facebook) - เมตา (โซเชียลมีเดีย)", "ticker": "META"},
    {"name": "Tesla - เทสลา (รถยนต์ไฟฟ้า)", "ticker": "TSLA"},
    {"name": "Berkshire Hathaway - เบิร์กเชียร์ แฮธาเวย์ (โฮลดิ้ง/บัฟเฟตต์)", "ticker": "BRK-B"},
    {"name": "TSMC - ไต้หวัน เซมิคอนดักเตอร์ (ผู้ผลิตชิป)", "ticker": "TSM"},
    {"name": "ASML - เอเอสเอ็มแอล (เครื่องจักรผลิตชิป)", "ticker": "ASML"}
]

# --- 2. ฐานข้อมูลแนะนำหุ้นเด่น 10 ตัว ตามกรอบเวลา (Stock Recommendations) ---
RECOMMENDATIONS = {
    "10 ปี (เน้นความมั่นคง ปันผลสูง หุ้นแข็งแกร่ง)": {
        "TH": [
            {"ticker": "PTT.BK", "reason": "ยักษ์ใหญ่พลังงาน มีธุรกิจต้นน้ำถึงปลายน้ำ ปันผลสูงและสม่ำเสมอ"},
            {"ticker": "CPALL.BK", "reason": "ครองส่วนแบ่งค้าปลีกและการกระจายสินค้าผ่าน 7-Eleven ทั่วประเทศ"},
            {"ticker": "AOT.BK", "reason": "ผูกขาดธุรกิจท่าอากาศยานหลักของไทย เติบโตตามอุตสาหกรรมท่องเที่ยวระยะยาว"},
            {"ticker": "ADVANC.BK", "reason": "ผู้นำเครือข่ายสื่อสาร กระแสเงินสดแข็งแกร่ง ปันผลสม่ำเสมอ"},
            {"ticker": "BDMS.BK", "reason": "เครือข่ายโรงพยาบาลใหญ่ที่สุดในประเทศ รองรับสังคมผู้สูงอายุยั่งยืน"},
            {"ticker": "KBANK.BK", "reason": "ธนาคารชั้นนำ ปรับตัวสู่ยุคดิจิทัลเต็มตัว ฐานรากมั่นคง"},
            {"ticker": "SCC.BK", "reason": "ปูนใหญ่ ผู้นำวัสดุก่อสร้างและเคมีภัณฑ์คู่สังคมไทยมายาวนาน"},
            {"ticker": "CPN.BK", "reason": "ผู้นำศูนย์การค้าเซ็นทรัล แหล่งรายได้ค่าเช่าแข็งแกร่งในทำเลทอง"},
            {"ticker": "BH.BK", "reason": "โรงพยาบาลระดับพรีเมียม ขวัญใจคนไข้ต่างชาติและ Medical Tourism"},
            {"ticker": "EGCO.BK", "reason": "หุ้นโรงไฟฟ้าข้ามชาติ กระแสเงินสดมั่นคง เหมาะแก่การถือรับปันผล"}
        ],
        "GLOBAL": [
            {"ticker": "MSFT", "reason": "ผู้นำระบบปฏิบัติการคลาวด์ Azure และพันธมิตรหลักของ OpenAI ยืนระยะได้ยาวมาก"},
            {"ticker": "AAPL", "reason": "ระบบนิเวศ (Ecosystem) ที่แข็งแกร่ง แบรนด์ทรงพลังพร้อมฐานลูกค้าที่เหนียวแน่น"},
            {"ticker": "GOOGL", "reason": "ผู้ครองส่วนแบ่ง Search Engine และโฆษณาออนไลน์รายใหญ่ที่สุดของโลก"},
            {"ticker": "BRK-B", "reason": "ถือครองพอร์ตโฟลิโอธุรกิจที่แข็งแกร่งและปลอดภัยที่สุดของ วอร์เรน บัฟเฟตต์"},
            {"ticker": "AMZN", "reason": "ยักษ์ใหญ่ E-commerce และผู้นำตลาดระบบคลาวด์สาธารณะอย่าง AWS"},
            {"ticker": "V", "reason": "Visa ผูกขาดระบบชำระเงินดิจิทัลทั่วโลก เก็บค่าธรรมเนียมสม่ำเสมอทุกยอดรูด"},
            {"ticker": "JNJ", "reason": "Johnson & Johnson หุ้นสุขภาพและการแพทย์ชั้นนำของโลก ปลอดภัยทุกวัฏจักรเศรษฐกิจ"},
            {"ticker": "PG", "reason": "Procter & Gamble ผู้นำสินค้าอุปโภคบริโภคจำเป็น แบรนด์แข็งแกร่งระดับตำนาน"},
            {"ticker": "KO", "reason": "Coca-Cola เจ้าของเครื่องดื่มยอดฮิตระดับโลก แบรนด์ไร้ผู้ต่อต้านยาวนาน"},
            {"ticker": "NSRGY", "reason": "Nestle ยักษ์ใหญ่ด้านอาหารชั้นนำของโลก แบรนด์ที่ทุกครัวเรือนต้องใช้งาน"}
        ]
    },
    "5 ปี (เน้นหุ้นเติบโตและปรับตัวตามเทรนด์ศตวรรษที่ 21)": {
        "TH": [
            {"ticker": "GULF.BK", "reason": "ขยายตัวเข้าสู่ธุรกิจพลังงานหมุนเวียน และการลงทุนด้านโครงสร้างพื้นฐานดิจิทัล"},
            {"ticker": "BDMS.BK", "reason": "ได้รับประโยชน์ต่อเนื่องจากการเป็นศูนย์กลางการแพทย์ระดับภูมิภาค"},
            {"ticker": "CPALL.BK", "reason": "การขยายสาขาไปต่างประเทศ (กัมพูชา, ลาว) และระบบ Delivery หนุนกำไร"},
            {"ticker": "BCH.BK", "reason": "โรงพยาบาลขยายฐานผู้ประกันตน และฐานคนไข้ตะวันออกกลางอย่างรวดเร็ว"},
            {"ticker": "CPAXT.BK", "reason": "Makro + Lotus's Synergy เต็มรูปแบบ การขายค้าส่งและค้าปลีกที่แข็งแกร่งขึ้น"},
            {"ticker": "CENTEL.BK", "reason": "ธุรกิจโรงแรมฟื้นตัวสมบูรณ์แบบ ควบคู่กับแบรนด์อาหารยอดนิยม"},
            {"ticker": "WHA.BK", "reason": "ผู้นำคลังสินค้าและนิคมอุตสาหกรรม ได้รับอานิสงส์จากการย้ายฐานผลิต"},
            {"ticker": "AMATA.BK", "reason": "พัฒนานิคมอุตสาหกรรมในพื้นที่ EEC ดึงดูดนักลงทุนกลุ่มยานยนต์ไฟฟ้า"},
            {"ticker": "TRUE.BK", "reason": "ควบรวมกิจการลดการผูกขาด เพิ่มความสามารถการสร้างกำไรในระยะกลาง"},
            {"ticker": "TIDLOR.BK", "reason": "สินเชื่อจำนำทะเบียนที่มีความแข็งแกร่งด้านเทคโนโลยีและแพลตฟอร์มสูงสุด"}
        ],
        "GLOBAL": [
            {"ticker": "NVDA", "reason": "ราชาชิป AI ผูกขาดตลาดฮาร์ดแวร์ประมวลผลประสิทธิภาพสูงเพื่อการประมวลผลยุคหน้า"},
            {"ticker": "TSM", "reason": "TSMC ผู้ผลิตชิปอันดับหนึ่งของโลก แบรนด์เทคโนโลยีทั่วโลกต้องพึ่งพาบริการ"},
            {"ticker": "META", "reason": "ผู้ครอบครองโซเชียลมีเดียหลักของโลก เดินหน้าลงทุนใน AI เพื่อความแม่นยำด้านโฆษณา"},
            {"ticker": "ASML", "reason": "ผู้เดียวในโลกที่ผลิตเครื่องพิมพ์ชิปแบบ EUV ขั้นสูง ปราศจากคู่แข่งโดยตรง"},
            {"ticker": "LLY", "reason": "Eli Lilly ผู้นำยารักษาโรคอ้วนและเบาหวาน ยอดขายเติบโตรวดเร็วที่สุดในกลุ่มยา"},
            {"ticker": "AVGO", "reason": "Broadcom ผู้นำชิปเครือข่ายความเร็วสูงและซอฟต์แวร์ระดับองค์กร"},
            {"ticker": "AMD", "reason": "ผู้ผลิตชิปประมวลผลและชิปเร่งความเร็ว AI ขยับเข้ามาชิงส่วนแบ่งการตลาดต่อเนื่อง"},
            {"ticker": "NFLX", "reason": "Netflix ผู้นำสตรีมมิ่งระดับสากล มีความสม่ำเสมอในการสร้างคอนเทนต์ยอดนิยม"},
            {"ticker": "UNH", "reason": "UnitedHealth เครือข่ายประกันสุขภาพที่ใหญ่ที่สุดในสหรัฐ เติบโตมั่นคงอย่างเป็นระบบ"},
            {"ticker": "QCOM", "reason": "Qualcomm ผู้นำเทคโนโลยีชิปและการสื่อสาร 5G ในสมาร์ทโฟนและรถยนต์ไฟฟ้า"}
        ]
    },
    "3 ปี (เน้นหุ้นที่มีปัจจัยบวกเฉพาะตัว เติบโตรวดเร็วระยะปานกลาง)": {
        "TH": [
            {"ticker": "WHA.BK", "reason": "ยอดขายที่ดินในนิคมอุตสาหกรรมพุ่งแรงจากกลุ่มยานยนต์ไฟฟ้าและ Data Center"},
            {"ticker": "BH.BK", "reason": "อัตราการทำกำไรปรับตัวสูงมาก จากเคสคนไข้ต่างชาติกลุ่มโรคยาก"},
            {"ticker": "MINT.BK", "reason": "ไมเนอร์ อินเตอร์เนชั่นแนล เติบโตจากการเปิดท่องเที่ยวทั่วโลกและกลุ่มยุโรป"},
            {"ticker": "SCB.BK", "reason": "ปรับโครงสร้างกลุ่มเป็นยานแม่ มุ่งเน้นสินเชื่อดิจิทัลและ Fintech ยุคใหม่"},
            {"ticker": "KTB.BK", "reason": "ผู้นำแอปเป๋าตัง ได้ประโยชน์จากโครงการรัฐบาลและฐานลูกค้าดิจิทัลขนาดใหญ่"},
            {"ticker": "SISB.BK", "reason": "โรงเรียนนานาชาติสิงคโปร์ ความต้องการเรียนหลักสูตรนานาชาติโตสูงมาก"},
            {"ticker": "GPSC.BK", "reason": "ธุรกิจพลังงานหมุนเวียนและแบตเตอรี่ในเครือ ปตท. เริ่มรับรู้รายได้เสถียรขึ้น"},
            {"ticker": "MASTER.BK", "reason": "ผู้นำรพ.ศัลยกรรมความงาม เติบโตรวดเร็วผ่านกลยุทธ์ซื้อและรวมกิจการ (M&P)"},
            {"ticker": "BA.BK", "reason": "การฟื้นตัวแบบก้าวกระโดดของสนามบินสมุยและสายการบินบางกอกแอร์เวย์ส"},
            {"ticker": "SAPPE.BK", "reason": "เครื่องดื่มนวัตกรรมไทยโกอินเตอร์ ยอดขายเติบโตสูงมากในตลาดยุโรปและเอเชีย"}
        ],
        "GLOBAL": [
            {"ticker": "TSLA", "reason": "ผู้นำนวัตกรรมรถยนต์ไฟฟ้า ระบบขับขี่อัตโนมัติ (FSD) และหุ่นยนต์เสมือนมนุษย์ Optimus"},
            {"ticker": "ANET", "reason": "Arista Networks ผู้จัดหาอุปกรณ์เครือข่ายสวิตชิ่งความเร็วสูงเพื่อตอบโจทย์ Data Center AI"},
            {"ticker": "PLTR", "reason": "Palantir ผู้นำแพลตฟอร์มวิเคราะห์ข้อมูลและ AI ปัญญาประดิษฐ์ให้แก่รัฐบาลและเอกชน"},
            {"ticker": "CRM", "reason": "Salesforce ซอฟต์แวร์จัดการลูกค้าสัมพันธ์ (CRM) ขยายตัวด้วยโซลูชัน Agentic AI"},
            {"ticker": "Uber", "reason": "ผู้นำการเรียกรถและส่งอาหาร เริ่มทำกำไรได้แข็งแกร่งและสม่ำเสมอเป็นครั้งแรก"},
            {"ticker": "PDD", "reason": "Pinduoduo/Temu ตลาดอีคอมเมิร์ซราคาประหยัดกำลังขยายตลาดทั่วโลกอย่างดุดัน"},
            {"ticker": "MELI", "reason": "MercadoLibre ผู้นำอีคอมเมิร์ซและระบบชำระเงินดิจิทัลไร้พรมแดนในภูมิภาคละตินอเมริกา"},
            {"ticker": "NOW", "reason": "ServiceNow ผู้นำแพลตฟอร์มเวิร์กโฟลว์ระดับองค์กรที่ขยาย AI เพิ่มมูลค่าการขายสูง"},
            {"ticker": "COST", "reason": "Costco ค้าปลีกระบบสมาชิกแสนแกร่ง ยอดขายมั่นคงและขยายสาขาต่อยอดสม่ำเสมอ"},
            {"ticker": "VRT", "reason": "Vertiv ผู้นำระบบระบายความร้อนระดับอุตสาหกรรมสำหรับ Data Center ประมวลผล AI"}
        ]
    },
    "1 ปี (เน้นหุ้นแนวโน้มเชิงบวกระยะสั้น และโอกาสเติบโตทางเทคนิคหรือรอบอุตสาหกรรม)": {
        "TH": [
            {"ticker": "TRUE.BK", "reason": "รับผลเชิงบวกจากการควบคุมต้นทุนและการแข่งขันที่สมเหตุสมผลมากขึ้นหลังรวมกิจการ"},
            {"ticker": "WHA.BK", "reason": "การลงนามซื้อขายที่ดินล็อตใหญ่กับบริษัทเทคโนโลยีระดับโลกเพื่อสร้าง Data Center"},
            {"ticker": "KTB.BK", "reason": "นโยบายการกระจายเม็ดเงินกระตุ้นเศรษฐกิจระยะสั้น และดอกเบี้ยรับทรงตัวระดับสูง"},
            {"ticker": "CPN.BK", "reason": "ยอดผู้ใช้บริการในศูนย์การค้ากลับมาสูงขึ้นเต็มพิกัด พร้อมเปิดโครงการใหม่ต่อเนื่อง"},
            {"ticker": "ADVANC.BK", "reason": "กำไรสะสมฟื้นตัว และได้รับผลบวกทางอ้อมจากยอดการสมัครแพ็คเกจอินเทอร์เน็ตความเร็วสูง"},
            {"ticker": "MINT.BK", "reason": "โรงแรมในเครือเข้าสู่ช่วง High Season ของการท่องเที่ยว และปริมาณเที่ยวบินเพิ่มขึ้น"},
            {"ticker": "TIDLOR.BK", "reason": "การควบคุมระดับ NPL เริ่มนิ่ง และความต้องการสินเชื่อระยะสั้นในระบบเศรษฐกิจพุ่ง"},
            {"ticker": "PLANB.BK", "reason": "สื่อโฆษณานอกบ้านฟื้นตัวรวดเร็วที่สุดสอดรับกิจกรรมส่งเสริมการขายช่วงเทศกาล"},
            {"ticker": "ITC.BK", "reason": "ยอดส่งออกอาหารสัตว์เลี้ยงฟื้นตัวอย่างแข็งแกร่งในตลาดสหรัฐอเมริกาและยุโรป"},
            {"ticker": "TOP.BK", "reason": "การเริ่มรับรู้รายได้จากโครงการขยายโรงกลั่น และค่าการกลั่นระยะสั้นทรงตัวดี"}
        ],
        "GLOBAL": [
            {"ticker": "NVDA", "reason": "ความต้องการชิปสถาปัตยกรรม Blackwell ทะลักตลาดอย่างต่อเนื่องในระยะสั้น"},
            {"ticker": "META", "reason": "ยอดดาวน์โหลดและโฆษณาใน Reels เพิ่มขึ้นรวดเร็ว ผนวกกับระบบประมูลโฆษณา AI มีประสิทธิภาพสูง"},
            {"ticker": "PLTR", "reason": "ยอดลงทะเบียนใช้งานแพลตฟอร์ม AIP ของฝั่งเอกชนโตทะลุกรอบคาดการณ์"},
            {"ticker": "LLY", "reason": "ขยายกำลังการผลิตยาลดน้ำหนักได้เต็มอัตราเพื่อรองรับดีมานด์ค้างสะสมทั่วโลก"},
            {"ticker": "VRT", "reason": "ความเร่งด่วนในการระบายความร้อนเพื่อสร้าง AI Data Center ยักษ์ใหญ่เร่งส่งมอบออเดอร์หนุนกำไร"},
            {"ticker": "APP", "reason": "AppLovin ผู้นำแพลตฟอร์มขับเคลื่อนการดาวน์โหลดแอปบนมือถือด้วยกลไกอัจฉริยะ AI"},
            {"ticker": "AMZN", "reason": "AWS ฟื้นตัวอย่างก้าวกระโดดด้วยดีมานด์รันซอฟต์แวร์ประมวลผลปัญญาประดิษฐ์"},
            {"ticker": "CRWD", "reason": "CrowdStrike ฟื้นความเชื่อมั่นหลังเหตุขัดข้องทางเทคนิค ผู้นำความปลอดภัยคลาวด์"},
            {"ticker": "MELI", "reason": "การขยายสาขาและยอดขายในฝั่งละตินอเมริกาช่วงเทศกาลเติบโตสูงกว่าตลาดพัฒนาแล้ว"},
            {"ticker": "TSLA", "reason": "การส่งมอบโมเดลรถรุ่นประหยัดและการเปิดเผยความก้าวหน้าด้านหุ่นยนต์ปัญญาประดิษฐ์"}
        ]
    }
}

# --- 3. แสดงส่วนแนะนำหุ้นเด่น 10 ตัว (Stock Recommendations Menu) ---
st.write("## 🎯 แนะนำหุ้นเด่น 10 ตัวแบ่งตามระยะเวลาถือครอง")
st.write("กดเลือกกรอบเวลาเพื่อดูรายการหุ้นที่น่าสนใจ พร้อมเหตุผลความน่าลงทุน")

timeframe_option = st.selectbox(
    "เลือกระยะเวลาถือครองที่คุณต้องการ:",
    list(RECOMMENDATIONS.keys())
)

recommendation_tab1, recommendation_tab2 = st.tabs(["🇹🇭 หุ้นไทย (Thailand SET)", "🌐 หุ้นโลก (Global Stocks)"])

with recommendation_tab1:
    st.write(f"### 🇹🇭 Top 10 หุ้นไทยสำหรับระยะเวลา {timeframe_option}")
    for idx, item in enumerate(RECOMMENDATIONS[timeframe_option]["TH"], start=1):
        st.write(f"**{idx}. {item['ticker']}** - {item['reason']}")

with recommendation_tab2:
    st.write(f"### 🌐 Top 10 หุ้นโลกสำหรับระยะเวลา {timeframe_option}")
    for idx, item in enumerate(RECOMMENDATIONS[timeframe_option]["GLOBAL"], start=1):
        st.write(f"**{idx}. {item['ticker']}** - {item['reason']}")

st.markdown("---")

# --- 4. ระบบค้นหาชื่อหุ้นอัจฉริยะจากชื่อบริษัท (Stock Autocomplete Search) ---
st.write("## 🔍 ค้นหาชื่อย่อหุ้นจากชื่อบริษัท")
search_query = st.text_input("พิมพ์ชื่อบริษัทที่ต้องการค้นหา (เช่น ปตท, Apple, Google, ธนาคาร):", "").strip()

selected_ticker = ""
if search_query:
    filtered_stocks = [
        item for item in STOCK_DATABASE
        if search_query.lower() in item["name"].lower() or search_query.lower() in item["ticker"].lower()
    ]

    if filtered_stocks:
        st.write("### ผลลัพธ์การค้นหาที่ใกล้เคียง:")
        for stock_item in filtered_stocks:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"🏢 **{stock_item['name']}**")
            with col2:
                if st.button(f"วิเคราะห์ {stock_item['ticker']}", key=f"btn_{stock_item['ticker']}"):
                    selected_ticker = stock_item["ticker"]
    else:
        st.warning("❌ ไม่พบผลลัพธ์ใกล้เคียงในฐานข้อมูล หากคุณมีรหัสหุ้นที่ต้องการวิเคราะห์อยู่แล้ว สามารถกรอกวิเคราะห์โดยตรงได้ที่ช่องด้านล่างเลยครับ")

st.markdown("---")

# --- 5. กล่องข้อความสำหรับระบุชื่อหุ้นวิเคราะห์โดยตรง ---
st.write("## ⚙️ ส่วนวิเคราะห์ความแข็งแกร่งของหุ้นรายตัว")
if selected_ticker:
    ticker_symbol = st.text_input("ระบุชื่อย่อหุ้นเพื่อตรวจวิเคราะห์:", value=selected_ticker).strip()
else:
    ticker_symbol = st.text_input("ระบุชื่อย่อหุ้นเพื่อตรวจวิเคราะห์:", "PTT.BK").strip()

def plot_technical_chart(symbol):
    try:
        # ดึงข้อมูลย้อนหลัง 1 ปีสำหรับการทำกราฟ
        df = yf.download(symbol, period="1y")
        if df.empty:
            return

        # คำนวณเส้นค่าเฉลี่ยเคลื่อนที่ (Simple Moving Average)
        df['SMA20'] = df['Close'].rolling(window=20).mean()
        df['SMA50'] = df['Close'].rolling(window=50).mean()

        # สร้างกราฟเทคนิคัลแท่งเทียน
        fig = go.Figure()

        # แท่งเทียน Candlestick
        fig.add_trace(go.Candlestick(
            x=df.index,
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name="ราคาหุ้น"
        ))

        # เส้นค่าเฉลี่ย 20 วัน
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df['SMA20'],
            line=dict(color='orange', width=1.5),
            name='SMA 20 วัน'
        ))

        # เส้นค่าเฉลี่ย 50 วัน
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df['SMA50'],
            line=dict(color='blue', width=1.5),
            name='SMA 50 วัน'
        ))

        fig.update_layout(
            title=f"📊 กราฟวิเคราะห์ทางเทคนิค (Candlestick & SMAs) ย้อนหลัง 1 ปี - {symbol.upper()}",
            xaxis_title="วันที่",
            yaxis_title="ราคา",
            xaxis_rangeslider_visible=False,
            template="plotly_white",
            height=500
        )

        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.warning(f"⚠️ ไม่สามารถสร้างกราฟเทคนิคัลได้: {e}")

def analyze_stock(ticker_symbol):
    stock = yf.Ticker(ticker_symbol)
    info = stock.info

    if not info or ('regularMarketPrice' not in info and 'currentPrice' not in info):
        st.error(f"❌ ไม่พบข้อมูลหุ้น '{ticker_symbol}' (หากเป็นหุ้นไทย กรุณาเติม .BK เช่น PTT.BK)")
        return

    name = info.get('longName', ticker_symbol.upper())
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

    if pe is not None:
        max_score += 15
        if 0 < pe <= 15:
            score += 15
            details.append(f"✅ P/E = {pe:.2f} เท่า (ราคาถูก คืนทุนเร็ว)")
        elif 15 < pe <= 25:
            score += 10
            details.append(f"⚠️ P/E = {pe:.2f} เท่า (ราคาเหมาะสมปานกลาง)")
        else:
            score += 3
            details.append(f"❌ P/E = {pe:.2f} เท่า (ราคาค่อนข้างแพง หรือขาดทุน)")
    else:
        details.append("➖ P/E = ไม่มีข้อมูล (อาจขาดทุนสุทธิ)")

    if pbv is not None:
        max_score += 10
        if pbv <= 1.5:
            score += 10
            details.append(f"✅ P/BV = {pbv:.2f} เท่า (ราคาไม่แพงเมื่อเทียบมูลค่าบัญชี)")
        elif pbv <= 3.0:
            score += 6
            details.append(f"⚠️ P/BV = {pbv:.2f} เท่า (สูงกว่ามูลค่าบัญชีปานกลาง)")
        else:
            score += 2
            details.append(f"❌ P/BV = {pbv:.2f} เท่า (ราคาสูงกว่ามูลค่าบัญชีมาก)")

    if roe is not None:
        max_score += 15
        roe_pct = roe * 100
        if roe_pct >= 15:
            score += 15
            details.append(f"✅ ROE = {roe_pct:.2f}% (สร้างผลตอบแทนผู้ถือหุ้นได้ยอดเยี่ยม)")
        elif roe_pct >= 8:
            score += 9
            details.append(f"⚠️ ROE = {roe_pct:.2f}% (สร้างผลตอบแทนระดับปานกลาง)")
        else:
            score += 2
            details.append(f"❌ ROE = {roe_pct:.2f}% (ประสิทธิภาพการทำกำไรต่ำ)")

    if npm is not None:
        max_score += 10
        npm_pct = npm * 100
        if npm_pct >= 15:
            score += 10
            details.append(f"✅ Net Profit Margin = {npm_pct:.2f}% (อัตรากำไรสุทธิสูง แข่งขันได้ดี)")
        elif npm_pct >= 5:
            score += 6
            details.append(f"⚠️ Net Profit Margin = {npm_pct:.2f}% (อัตรากำไรปานกลาง)")
        else:
            score += 2
            details.append(f"❌ Net Profit Margin = {npm_pct:.2f}% (อัตรากำไรบางมาก)")

    if rev_growth is not None:
        max_score += 10
        rg_pct = rev_growth * 100
        if rg_pct >= 10:
            score += 10
            details.append(f"✅ Revenue Growth = {rg_pct:.2f}% (รายได้เติบโตโดดเด่น)")
        elif rg_pct > 0:
            score += 6
            details.append(f"⚠️ Revenue Growth = {rg_pct:.2f}% (รายได้เติบโตช้า)")
        else:
            score += 1
            details.append(f"❌ Revenue Growth = {rg_pct:.2f}% (รายได้หดตัว)")

    if earn_growth is not None:
        max_score += 10
        eg_pct = earn_growth * 100
        if eg_pct >= 15:
            score += 10
            details.append(f"✅ Earnings Growth = {eg_pct:.2f}% (กำไรเติบโตก้าวกระโดด)")
        elif eg_pct > 0:
            score += 6
            details.append(f"⚠️ Earnings Growth = {eg_pct:.2f}% (กำไรเติบโตเล็กน้อย)")
        else:
            score += 1
            details.append(f"❌ Earnings Growth = {eg_pct:.2f}% (กำไรลดลง)")

    if de_ratio is not None:
        max_score += 10
        de = de_ratio / 100
        if sector == 'Financial Services':
            score += 8
            details.append(f"ℹ️ D/E Ratio = {de:.2f} เท่า (กลุ่มการเงินมีหนี้สูงตามธรรมชาติธุรกิจ)")
        elif de <= 1.0:
            score += 10
            details.append(f"✅ D/E Ratio = {de:.2f} เท่า (หนี้สินต่ำ ฐานะการเงินปลอดภัย)")
        elif de <= 2.0:
            score += 5
            details.append(f"⚠️ D/E Ratio = {de:.2f} เท่า (หนี้สินปานกลาง)")
        else:
            score += 1
            details.append(f"❌ D/E Ratio = {de:.2f} เท่า (หนี้สินสูง เสี่ยงดอกเบี้ยจ่าย)")

    if current_ratio is not None:
        max_score += 10
        if current_ratio >= 1.5:
            score += 10
            details.append(f"✅ Current Ratio = {current_ratio:.2f} เท่า (สภาพคล่องระยะสั้นดีมาก)")
        elif current_ratio >= 1.0:
            score += 6
            details.append(f"⚠️ Current Ratio = {current_ratio:.2f} เท่า (สภาพคล่องพอใช้)")
        else:
            score += 2
            details.append(f"❌ Current Ratio = {current_ratio:.2f} เท่า (สภาพคล่องตึงตัว)")

    div_pct = (div_yield * 100) if div_yield else 0
    max_score += 10
    if div_pct >= 4.0:
        score += 10
        details.append(f"✅ Dividend Yield = {div_pct:.2f}% (ปันผลสูง จ่ายสม่ำเสมอ)")
    elif div_pct >= 2.0:
        score += 6
        details.append(f"⚠️ Dividend Yield = {div_pct:.2f}% (ปันผลระดับปานกลาง)")
    else:
        score += 3
        details.append(f"ℹ️ Dividend Yield = {div_pct:.2f}% (เน้นนำกำไรไปขยายธุรกิจมากกว่าปันผล)")

    final_score = (score / max_score * 100) if max_score > 0 else 0

    if final_score >= 75:
        verdict = "🌟 น่าลงทุนมาก (พื้นฐานแกร่ง ราคาเหมาะสม)"
        st.balloons()
    elif final_score >= 55:
        verdict = "👍 น่าลงทุนปานกลาง (ทยอยสะสมเมื่อราคาย่อตัว)"
    elif final_score >= 40:
        verdict = "⚖️ ควรชะลอ/รอดูงบการเงิน (มีจุดที่ต้องระวัง)"
    else:
        verdict = "🚫 ไม่แนะนำให้ลงทุนระยะยาว"

    rg_val = (rev_growth * 100) if rev_growth else 0
    eg_val = (earn_growth * 100) if earn_growth else 0
    beta_val = beta if beta else 1.0

    if eg_val >= 15 and rg_val >= 10:
        horizon = "3 - 5 ปีขึ้นไป (หุ้นเติบโตสูง)"
    elif div_pct >= 4.5 and beta_val < 1.0:
        horizon = "5 - 10 ปีขึ้นไป (หุ้นปันผล/ตั้งรับ)"
    else:
        horizon = "2 - 3 ปี (ถือระยะกลาง)"

    # แสดงกราฟเทคนิคัลแบบจำลอง
    plot_technical_chart(ticker_symbol)

    st.subheader(f"📊 ผลการวิเคราะห์: {name} ({ticker_symbol.upper()})")
    st.info(f"กลุ่มอุตสาหกรรม: {sector} | ราคาปัจจุบัน: {price:,.2f} {currency}")

    st.write("### 📋 รายละเอียดปัจจัยพื้นฐาน:")
    for item in details:
        st.write(item)

    st.metric(label="คะแนนความแข็งแกร่งรวม", value=f"{final_score:.1f} / 100")
    st.write(f"**💡 สรุปความน่าลงทุน:** {verdict}")
    st.write(f"**⏳ ระยะเวลาถือครองที่แนะนำ:** {horizon}")

if st.button("เริ่มวิเคราะห์หุ้น"):
    with st.spinner("กำลังวิเคราะห์..."):
        analyze_stock(ticker_symbol)
