import pytest
from selenium import webdriver
from config.config import BROWSER, STEP_DELAY


def pytest_addoption(parser):
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Chạy trình duyệt ở chế độ headless (không mở cửa sổ)",
    )


@pytest.fixture
def download_dir(tmp_path):
    path = tmp_path / "downloads"
    path.mkdir()
    return path


@pytest.fixture
def driver(request, download_dir):
    headless = request.config.getoption("--headless")

    if BROWSER == "chrome":
        options = webdriver.ChromeOptions()
        options.add_experimental_option("prefs", {
            # tắt popup lưu / cảnh báo mật khẩu
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
            # tải thẳng file, không mở PDF
            "download.default_directory": str(download_dir),
            "download.prompt_for_download": False,
            "plugins.always_open_pdf_externally": True,
        })
        options.add_argument("--disable-features=PasswordLeakDetection,PasswordCheck")
        options.add_argument("--incognito")
        if headless:
            options.add_argument("--headless=new")
            options.add_argument("--window-size=1920,1080")
        drv = webdriver.Chrome(options=options)
        # incognito bỏ qua download prefs
        drv.execute_cdp_cmd(
            "Page.setDownloadBehavior",
            {"behavior": "allow", "downloadPath": str(download_dir)},
        )
    elif BROWSER == "firefox":
        options = webdriver.FirefoxOptions()
        options.set_preference("browser.download.folderList", 2)
        options.set_preference("browser.download.dir", str(download_dir))
        options.set_preference("browser.helperApps.neverAsk.saveToDisk", "application/pdf")
        options.set_preference("pdfjs.disabled", True)
        if headless:
            options.add_argument("-headless")
            options.add_argument("--width=1920")
            options.add_argument("--height=1080")
        drv = webdriver.Firefox(options=options)
    else:
        raise ValueError(f"Browser không hỗ trợ: {BROWSER}")

    drv.step_delay = 0 if headless else STEP_DELAY
    drv.download_dir = download_dir

    if not headless:
        drv.maximize_window()
    yield drv
    drv.quit()
