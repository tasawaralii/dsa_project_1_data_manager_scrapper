from PyQt5.QtCore import QThread, pyqtSignal
import requests, random, time, os, json
from bs4 import BeautifulSoup
import datetime, csv, re

HISTORY_PATH = "data/mal/history.json"
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:118.0) Gecko/20100101 Firefox/118.0",
]

def load_history():
    if os.path.exists(HISTORY_PATH):
        with open(HISTORY_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"last_page": 0, "completed_pages": [], "failed_pages": [], "total_pages": 0, "status": "idle"}

def save_history(history):
    os.makedirs(os.path.dirname(HISTORY_PATH), exist_ok=True)
    with open(HISTORY_PATH, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


class ScraperWorker(QThread):
    progress = pyqtSignal(int, int)
    log = pyqtSignal(str)
    finished = pyqtSignal(str)

    def __init__(self, start_page=1, limit=500, parent=None):
        super().__init__(parent)
        self.start_page = start_page
        print("Start page",self.start_page)
        self.limit = limit
        self.is_paused = False
        self.is_stopped = False
        
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
        self.csv_path = f"data/mal/scraped_page_{self.start_page}-{self.start_page + (self.limit//50)}_{timestamp}.csv"
        os.makedirs(os.path.dirname(self.csv_path), exist_ok=True)
        
    def write_csv_row(self, rows):
        file_exists = os.path.exists(self.csv_path)
        with open(self.csv_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            if not file_exists:
                writer.writeheader()
            writer.writerows(rows)

    def pause(self):
        self.is_paused = True

    def resume(self):
        self.is_paused = False

    def stop(self):
        self.is_stopped = True

    def run(self):
        base_url = "https://myanimelist.net/topanime.php?limit="
        history = load_history()
        total_pages = self.limit // 50
        history["total_pages"] = total_pages
        history["status"] = "running"
        save_history(history)
        
        start_limit = (self.start_page - 1) * 50
        print(start_limit)
        end_limit = start_limit + total_pages * 50

        for offset in range(start_limit, end_limit, 50):
            if self.is_stopped:
                self.log.emit("🛑 Scraping stopped.")
                break

            while self.is_paused:
                self.msleep(200)

            page = (offset // 50) + 1
            print(page)
            html_path = f"data/mal/html/page_{page}.html"
            headers = {"User-Agent": random.choice(USER_AGENTS)}
            self.log.emit(f"Scraping page {page} | {page-self.start_page}/{total_pages}...")

            try:
                res = requests.get(base_url + str(offset), headers=headers, timeout=10)
                soup = BeautifulSoup(res.text, "html.parser")
                rows = soup.select(".ranking-list")

                if not rows:
                    self.log.emit(f"⚠️ No rows found on page {page}")
                    continue
                
                parsed = []
                for row in rows:
                    title = row.select_one(".detail h3 a").text.strip()
                    score = row.select_one(".score-label").text.strip()
                    score = float(score) if score.replace('.', '', 1).isdigit() else 0.0

                    info_text = row.select_one(".information").get_text(separator=" ", strip=True)

                    type_match = re.search(r"([A-Za-z]+)\s*\((\d+)\s*eps\)", info_text)
                    date_match = re.search(r"([A-Za-z]{3}\s\d{4})\s*-\s*([A-Za-z]{3}\s\d{4})", info_text)
                    members_match = re.search(r"([\d,]+)\s*members", info_text)

                    anime_type = type_match.group(1) if type_match else "N/A"
                    episodes = int(type_match.group(2)) if type_match else 0
                    start_date = date_match.group(1) if date_match else "N/A"
                    end_date = date_match.group(2) if date_match else "N/A"
                    members = int(members_match.group(1).replace(",", "")) if members_match else 0

                    parsed.append({
                        "title": title,
                        "score": score,
                        "type": anime_type,
                        "episodes": episodes,
                        "start_date": start_date,
                        "end_date": end_date,
                        "members": members,
                        "page": page
                    })

                self.write_csv_row(parsed)
                self.log.emit(f"✅ Page {page} written → {self.csv_path}")
            except Exception as e:
                self.log.emit(f"❌ Error on page {page}: {e}")

                html = "\n".join(str(row) for row in rows)
                os.makedirs(os.path.dirname(html_path), exist_ok=True)
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(html)

                history["completed_pages"].append(page)
                history["last_page"] = page
                save_history(history)
                self.log.emit(f"✅ Page {page} saved ({len(rows)} entries)")
            except Exception as e:
                self.log.emit(f"❌ Error on page {page}: {e}")

            self.progress.emit(page-self.start_page+1, total_pages)
            time.sleep(random.uniform(1.0, 2.5))

        history["status"] = "completed"
        save_history(history)
        self.finished.emit(self.csv_path)