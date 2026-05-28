from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
import pandas as pd
import time

# Setup Selenium WebDriver
driver_path = r'D:\tokopedia\chromedriver.exe'  # Ganti dengan lokasi chromedriver Anda
service = Service(driver_path)
options = webdriver.ChromeOptions()
options.add_argument('--start-maximized')  # Membuka browser dengan ukuran penuh
options.add_argument('--ignore-certificate-errors')  # Menonaktifkan verifikasi sertifikat SSL
options.add_argument('--disable-web-security')  # Menonaktifkan pengamanan web
driver = webdriver.Chrome(service=service, options=options)

# Buka halaman produk
url = "https://tokopedia.link/cb2xJfK1UOb"
driver.get(url)
time.sleep(10)  # Tunggu halaman selesai memuat

# Fungsi untuk scroll halaman ke bawah
def scroll_to_bottom():
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)  # Tunggu 2 detik untuk memuat konten baru

# Scroll 1 kali untuk memastikan konten dimuat
for _ in range(1):
    scroll_to_bottom()

# Tunggu beberapa detik setelah scroll
time.sleep(2)

# Temukan dan klik tombol "Ulasan"
try:
    ulasan_button = driver.find_element(By.XPATH, "//button[@aria-selected='false'][@data-testid='review']")
    ulasan_button.click()
    time.sleep(2)  # Tunggu beberapa detik untuk memastikan halaman ulasan tampil
    print("Tombol Ulasan berhasil diklik.")
except Exception as e:
    print("Terjadi kesalahan saat mencoba mengklik tombol Ulasan:", e)

time.sleep(10)  # Tunggu halaman selesai memuat

# Inisialisasi list untuk menyimpan data
data = {
    "Nama User": [],
    "Tanggal Review": [],
    "Komentar": [],
    "Kendala": [],
    "Varian": [],
    "Rating": []
}

# Fungsi untuk mengambil ulasan dari halaman saat ini
def get_reviews():
    # Cari elemen ulasan
    reviews = driver.find_elements(By.CLASS_NAME, "css-72zbc4")  # Ganti class sesuai dengan struktur Tokopedia terbaru
    for review in reviews:
        # Nama User
        name = review.find_element(By.CLASS_NAME, "name").text
        data["Nama User"].append(name)

        # Tanggal Review
        date = review.find_element(By.CLASS_NAME, "css-1dfgmtm-unf-heading").text
        data["Tanggal Review"].append(date)

        # Varian
        try:
            variant = review.find_element(By.CSS_SELECTOR, '[data-testid="lblVarian"]').text
            # Menghapus bagian "Varian: " dari teks yang ditemukan
            variant = variant.replace("Varian: ", "").strip()
        except:
            variant = "Tidak ada informasi varian"
        data["Varian"].append(variant)

        # Komentar
        show_more = review.find_elements(By.CLASS_NAME, "css-89c2tx")
        if show_more:
            show_more[0].click()
            time.sleep(1)  # Tunggu komentar penuh tampil

        try:
            comment = review.find_element(By.CSS_SELECTOR, '[data-testid="lblItemUlasan"]').text
        except:
            comment = "Tidak ada komentar"
        data["Komentar"].append(comment)

        # Kendala
        try:
            kendala = review.find_element(By.CLASS_NAME, "css-zhjnk4-unf-heading").text
            # Menghapus bagian "Kendala: " dari teks yang ditemukan
            kendala = kendala.replace("Kendala: ", "").strip()
        except:
            kendala = "Tidak ada kendala"
        data["Kendala"].append(kendala)

        # Rating
        try:
            rating = review.find_element(By.CLASS_NAME, "rating").get_attribute("aria-label")
        except:
            rating = "Tidak ada rating"
        data["Rating"].append(rating)

# Loop untuk menavigasi halaman ulasan
while True:
    get_reviews()
    try:
        # Coba temukan tombol "Laman berikutnya"
        next_button = driver.find_element(By.XPATH, "//button[@aria-label='Laman berikutnya']")
        next_button.click()
        time.sleep(5)  # Tunggu halaman berikutnya selesai dimuat
    except:
        print("Tidak ada tombol 'Laman berikutnya'. Proses scraping selesai.")
        break

# Tutup browser
driver.quit()

# Buat DataFrame dari data
df = pd.DataFrame(data)

# Tampilkan DataFrame di Command Prompt
print(df)

# Simpan ke file Excel
df.to_excel("tokopedia_reviews.xlsx", index=False)

print("Data berhasil disimpan di 'tokopedia_reviews.xlsx'")