# automation-framework

Pytest + Selenium (Page Object Model) cho https://www.saucedemo.com

## Yêu cầu
- Python 3.13 (hoặc ghi đúng phiên bản bạn dùng)
- Google Chrome (Selenium tự tải driver, không cần cài chromedriver)

## Cài đặt
```bash
git clone <link-repo>
cd <thu-muc-repo>
python -m venv venv

# Windows (PowerShell):
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
pytest
```
