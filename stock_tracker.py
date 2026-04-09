import yfinance as yf
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Gmail credentials
SENDER_EMAIL = "YOUR_EMAIL@gmail.com"  # Change this to your Gmail
SENDER_PASSWORD = "YOUR_APP_PASSWORD"  # Change this to your 16-char password
RECEIVER_EMAIL = "YOUR_EMAIL@gmail.com"  # Where to send reports

def get_high_volume_stocks():
    """Fetch major stocks and sort by trading volume"""
    # Top 50 stocks from major indices
    symbols = [
        "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "BERKB",
        "JNJ", "WMT", "JPM", "PG", "V", "UNH", "HD", "MA", "DIS", "NFLX",
        "PYPL", "ADBE", "CMCSA", "PEP", "KO", "COST", "MCD", "BA", "IBM",
        "INTC", "CSCO", "AMD", "QCOM", "AVGO", "ASML", "AMAT", "LRCX",
        "KLAC", "MRVL", "MSTR", "CRWD", "ZM", "OKTA", "SPLK", "DDOG",
        "SNPS", "CDNS", "MCHP", "SLAB", "SWKS", "INTU", "CRM", "NTES"
    ]
    
    print("Fetching stock data...")
    stocks_data = []
    
    for symbol in symbols:
        try:
            stock = yf.Ticker(symbol)
            hist = stock.history(period="1d")
            
            if len(hist) > 0:
                volume = hist['Volume'].iloc[-1]
                price = hist['Close'].iloc[-1]
                stocks_data.append({
                    'Symbol': symbol,
                    'Price': f"${price:.2f}",
                    'Volume': f"{int(volume):,}"
                })
        except:
            pass
    
    # Sort by volume (highest first)
    df = pd.DataFrame(stocks_data)
    df['Volume_Numeric'] = df['Volume'].str.replace(',', '').astype(int)
    df = df.sort_values('Volume_Numeric', ascending=False)
    
    return df[['Symbol', 'Price', 'Volume']].head(20)

def send_email(df):
    """Send report via Gmail"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Create HTML email
    html_content = f"""
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2>📈 Stock Volume Report</h2>
        <p><strong>Generated:</strong> {timestamp}</p>
        
        <table border="1" cellpadding="10" cellspacing="0" style="border-collapse: collapse; width: 100%;">
            <tr style="background-color: #4CAF50; color: white;">
                <th>Stock Symbol</th>
                <th>Current Price</th>
                <th>Trading Volume</th>
            </tr>
    """
    
    for idx, row in df.iterrows():
        html_content += f"""
            <tr>
                <td><strong>{row['Symbol']}</strong></td>
                <td>{row['Price']}</td>
                <td>{row['Volume']}</td>
            </tr>
        """
    
    html_content += """
        </table>
        <p style="margin-top: 20px; color: #666;">
            💡 <em>High volume stocks often indicate strong market interest. Always do your own research before trading!</em>
        </p>
    </body>
    </html>
    """
    
    # Send email
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECEIVER_EMAIL
        msg['Subject'] = f"📊 Stock Volume Alert - {timestamp.split()[0]}"
        msg.attach(MIMEText(html_content, 'html'))
        
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"✅ Email sent to {RECEIVER_EMAIL}")
    except Exception as e:
        print(f"❌ Error sending email: {e}")

if __name__ == "__main__":
    df = get_high_volume_stocks()
    print(df)
    send_email(df)
