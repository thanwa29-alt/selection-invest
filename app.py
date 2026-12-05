import streamlit as st
import yfinance as yf

st.set_page_config(page_title="ระบบวิเคราะห์หุ้นอัตโนมัติ", page_icon="📈", layout="centered")

st.title("📈 ระบบวิเคราะห์ปัจจัยพื้นฐานหุ้นอัตโนมัติ")
st.write("กรอกชื่อย่อหุ้นเพื่อประเมินความน่าลงทุนและระยะเวลาถือครองที่แนะนำ (หุ้นไทยให้เติม `.BK` เช่น `PTT.BK`, `ADVANC.BK` | หุ้นอเมริกา เช่น `AAPL`, `NVDA`)")

ticker_symbol = st.text_input("🔍 กรอกชื่อย่อหุ้น (Ticker):", value="PTT.BK").strip().upper()

if st.button("วิเคราะห์หุ้น", type="primary"):
    if not ticker_symbol:
        st.warning("กรุณากรอกชื่อย่อหุ้นก่อนกดวิเคราะห์")
    else:
        with st.spinner(f"กำลังดึงข้อมูลและวิเคราะห์ {ticker_symbol}..."):
            stock = yf.Ticker(ticker_symbol)
            info = stock.info

            if not info or ('regularMarketPrice' not in info and 'currentPrice' not in info):
                st.error(f"❌ ไม่พบข้อมูลหุ้น '{ticker_symbol}' (หากเป็นหุ้นไทย กรุณาเติม .BK ต่อท้าย เช่น SCB.BK)")
            else:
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
