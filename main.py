import requests
import json
from datetime import datetime
import time
import os
import sys

# ============ 설정 ============
KIWOOM_APP_KEY = "smu9Y1_iX3rCGD9GDZD9JyEKrvTORwAD_nUU2w-bfAY"
KIWOOM_APP_SECRET = "aDJ4Pr3H9csznSq3NpWZx8iiPVrUKl-KRKx08XMhIYM"
KIWOOM_ACCOUNT = "5034-1015"

TELEGRAM_TOKEN = "8916195612:AAEie0m5GmzTby2dqRD1Zcp69ld2p00Jxfs"
TELEGRAM_CHAT_ID = "anywayRicher"

# 키움 API 기본 URL (실거래 서버 - 포트 9443)
KIWOOM_BASE_URL = "https://openapi.kiwoom.com:9443"

def get_access_token():
    """키움 API 접근 토큰 발급"""
    try:
        url = f"{KIWOOM_BASE_URL}/oauth2/Approval"
        
        headers = {
            "Content-Type": "application/json"
        }
        
        params = {
            "appkey": KIWOOM_APP_KEY,
            "appsecret": KIWOOM_APP_SECRET,
            "grant_type": "client_credentials"
        }
        
        print(f"🔄 토큰 발급 요청")
        
        response = requests.post(url, headers=headers, json=params, timeout=10, verify=False)
        
        print(f"📥 응답 상태: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            access_token = data.get('access_token')
            
            if access_token:
                print(f"✅ 토큰 발급 성공!")
                return access_token
            else:
                print(f"❌ 응답에 access_token 없음")
                return None
        else:
            print(f"❌ 토큰 발급 실패: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ 토큰 발급 오류: {e}")
        return None

def get_portfolio_data(access_token):
    """포트폴리오 데이터 수집"""
    try:
        headers = {
            "authorization": f"Bearer {access_token}",
            "appkey": KIWOOM_APP_KEY,
            "appsecret": KIWOOM_APP_SECRET,
            "tr_id": "TTTC8434R"
        }
        
        url = f"{KIWOOM_BASE_URL}/uapi/domestic-stock/v1/trading/inquire-account"
        
        params = {
            "CANO": KIWOOM_ACCOUNT.split('-')[0],
            "ACNT_PRDT_CD": KIWOOM_ACCOUNT.split('-')[1],
            "INQR_DVSN_CD": "02",
            "UNPR_DVSN": "01",
            "FUND_STNSL_Amt_DVSN_CD": "01",
            "FNCG_AMT_AUTO_RDPT_YN": "N",
            "PRCS_DVSN_CD": "00",
            "CTX_AREA_FK100": "",
            "CTX_AREA_NK100": ""
        }
        
        print(f"📤 포트폴리오 조회 요청...")
        
        response = requests.get(url, headers=headers, params=params, timeout=10, verify=False)
        
        print(f"📥 응답 상태: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 포트폴리오 조회 성공")
            return data
        else:
            print(f"❌ 포트폴리오 조회 실패: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ API 호출 오류: {e}")
        return None

def save_portfolio_data(data):
    """수집한 데이터를 JSON 파일로 저장"""
    try:
        os.makedirs("portfolio_data", exist_ok=True)
        
        today = datetime.now().strftime("%Y-%m-%d")
        filename = f"portfolio_data/{today}.json"
        
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                records = json.load(f)
        else:
            records = []
        
        record = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data": data
        }
        records.append(record)
        
        with open(filename, 'w') as f:
            json.dump(records, f, indent=2, ensure_ascii=False)
        
        print(f"💾 데이터 저장: {filename}")
        
    except Exception as e:
        print(f"❌ 데이터 저장 오류: {e}")

def send_telegram_message(data):
    """Telegram으로 알림 전송"""
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        message = f"""
📊 포트폴리오 자동 수집 알림

⏰ 수집 시간: {timestamp}
✅ 상태: 수집 완료

계좌: {KIWOOM_ACCOUNT}

데이터는 웹 대시보드에 자동으로 반영됩니다.
        """
        
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        params = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message.strip()
        }
        
        response = requests.post(url, params=params, timeout=10)
        
        if response.status_code == 200:
            print("✉️ Telegram 알림 전송 완료")
        else:
            print(f"❌ Telegram 알림 전송 실패: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Telegram 알림 오류: {e}")

def collect_portfolio_data():
    """포트폴리오 데이터 수집 메인 함수"""
    print(f"\n{'='*60}")
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 데이터 수집 시작")
    print(f"{'='*60}")
    
    access_token = get_access_token()
    if not access_token:
        print("❌ 토큰 발급 실패")
        return False
    
    portfolio_data = get_portfolio_data(access_token)
    
    if portfolio_data:
        save_portfolio_data(portfolio_data)
        send_telegram_message(portfolio_data)
        print("✅ 데이터 수집 완료\n")
        return True
    else:
        print("❌ 데이터 수집 실패\n")
        return False

if __name__ == "__main__":
    print("🚀 키움 포트폴리오 자동 수집 시스템")
    print(f"⏰ 시작 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    collect_portfolio_data()
