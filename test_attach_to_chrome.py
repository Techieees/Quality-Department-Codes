from selenium import webdriver
from selenium.webdriver.chrome.options import Options

options = Options()
options.add_experimental_option(
    "debuggerAddress", "127.0.0.1:9222"
)

driver = webdriver.Chrome(options=options)

driver.get(
    "https://acc.autodesk.com/build/forms/projects/4c800f1f-6c6a-48c0-92dc-ec9e93c23b79/field-reports"
)
