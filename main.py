from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager
import time
import json
from datetime import datetime


class AdvancedElementChecker:
    def __init__(self):
        self.results = []
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def setup_browsers(self):
        """Настройка браузеров Chrome и Edge"""
        print("🔄 Запускаем браузеры...")
        try:
            self.drivers = {
                "chrome": webdriver.Chrome(service=ChromeService(ChromeDriverManager().install())),
                "edge": webdriver.Edge(service=EdgeService(EdgeChromiumDriverManager().install()))
            }

            for name, driver in self.drivers.items():
                driver.maximize_window()
                print(f"✅ {name.capitalize()} браузер запущен")

        except Exception as e:
            print(f"❌ Ошибка при запуске браузеров: {e}")
            # Альтернативный способ если webdriver_manager не работает
            try:
                self.drivers = {
                    "chrome": webdriver.Chrome(),
                    "edge": webdriver.Edge()
                }
                for name, driver in self.drivers.items():
                    driver.maximize_window()
                print("✅ Браузеры запущены (альтернативный метод)")
            except Exception as e2:
                print(f"❌ Критическая ошибка: {e2}")
                self.drivers = {}

    def highlight_element(self, driver, element):
        """Визуально выделить элемент на странице"""
        try:
            driver.execute_script("arguments[0].style.border='3px solid red'", element)
        except:
            pass  # Игнорируем ошибки выделения

    def get_element_info(self, driver, element, selector):
        """Получить подробную информацию об элементе"""
        return {
            "selector": selector,
            "text": element.text[:100] + "..." if len(element.text) > 100 else element.text,
            "tag_name": element.tag_name,
            "size": element.size,
            "location": element.location,
            "is_displayed": element.is_displayed(),
            "is_enabled": element.is_enabled()
        }

    def check_elements_advanced(self):
        """Продвинутая проверка элементов"""
        if not self.drivers:
            print("❌ Браузеры не запущены, пропускаем проверку")
            return

        sites = [
            {
                "name": "Example Domain",
                "url": "https://example.com",
                "elements": ["h1", "p", "a"]
            },
            {
                "name": "Python Official",
                "url": "https://python.org",
                "elements": ["a[href*='/downloads/']", "#id-search-field", "nav.main-navigation"]
            },
            {
                "name": "GitHub",
                "url": "https://github.com",
                "elements": [".octicon-mark-github", "input[placeholder*='Search']", "header"]
            },
            {
                "name": "Google",
                "url": "https://google.com",
                "elements": ["[name='q']", "input[title='Search']", "div#searchform"]
            }
        ]

        for site in sites:
            print(f"\n{'=' * 50}")
            print(f"🔍 Проверяем: {site['name']}")
            print(f"🌐 URL: {site['url']}")
            print(f"{'=' * 50}")

            site_result = {
                "site_name": site["name"],
                "url": site["url"],
                "browser_results": {}
            }

            for browser_name, driver in self.drivers.items():
                print(f"\n🖥️ Браузер: {browser_name.upper()}")

                try:
                    # Замер времени загрузки
                    start_time = time.time()
                    driver.get(site["url"])
                    load_time = time.time() - start_time

                    print(f"⏱️ Время загрузки: {load_time:.2f} сек")

                    browser_elements = []

                    for element_selector in site["elements"]:
                        try:
                            element = driver.find_element(By.CSS_SELECTOR, element_selector)

                            # Визуально выделяем элемент
                            self.highlight_element(driver, element)

                            # Получаем информацию об элементе
                            element_info = self.get_element_info(driver, element, element_selector)
                            element_info["status"] = "found"
                            element_info["load_time"] = load_time

                            print(f"   ✅ Найден: {element_selector}")
                            if element_info['text'].strip():
                                print(f"      📝 Текст: {element_info['text']}")
                            print(f"      🏷️ Тег: {element_info['tag_name']}")
                            print(f"      📏 Размер: {element_info['size']['width']}x{element_info['size']['height']}")

                            browser_elements.append(element_info)

                        except Exception as e:
                            print(f"   ❌ Не найден: {element_selector}")
                            browser_elements.append({
                                "selector": element_selector,
                                "status": "not_found",
                                "error": str(e)
                            })

                        time.sleep(0.5)  # Короткая пауза между проверками

                    site_result["browser_results"][browser_name] = browser_elements

                except Exception as e:
                    print(f"❌ Ошибка при проверке сайта в {browser_name}: {e}")
                    site_result["browser_results"][browser_name] = [{
                        "status": "error",
                        "error": f"Не удалось загрузить страницу: {e}"
                    }]

            self.results.append(site_result)

    def compare_browsers(self):
        """Сравнить результаты между Chrome и Edge"""
        if not self.results:
            print("❌ Нет данных для сравнения")
            return

        print(f"\n{'=' * 60}")
        print("📊 СРАВНЕНИЕ РЕЗУЛЬТАТОВ: CHROME vs EDGE")
        print(f"{'=' * 60}")

        for site in self.results:
            print(f"\n📋 Сайт: {site['site_name']}")

            chrome_results = site['browser_results'].get('chrome', [])
            edge_results = site['browser_results'].get('edge', [])

            if not chrome_results or not edge_results:
                print("   ⚠️ Нет данных для одного из браузеров")
                continue

            for i in range(min(len(chrome_results), len(edge_results))):
                chrome_elem = chrome_results[i]
                edge_elem = edge_results[i]
                selector = chrome_elem.get('selector', 'unknown')

                chrome_status = chrome_elem.get('status', 'unknown')
                edge_status = edge_elem.get('status', 'unknown')

                if chrome_status == edge_status == 'found':
                    # Сравниваем дополнительные параметры
                    chrome_text = chrome_elem.get('text', '').strip()
                    edge_text = edge_elem.get('text', '').strip()

                    if chrome_text == edge_text:
                        print(f"   ✅ {selector} - Одинаково в обоих браузерах")
                    else:
                        print(f"   🔄 {selector} - Текст различается")
                        print(f"      Chrome: {chrome_text[:50]}...")
                        print(f"      Edge: {edge_text[:50]}...")

                elif chrome_status != edge_status:
                    print(f"   ⚠️ {selector} - Различается: Chrome={chrome_status}, Edge={edge_status}")
                else:
                    print(f"   ❓ {selector} - Статус: Chrome={chrome_status}, Edge={edge_status}")

    def save_results(self):
        """Сохранить результаты в JSON файл"""
        if not self.results:
            print("❌ Нет данных для сохранения")
            return

        filename = f"element_check_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        report = {
            "timestamp": self.timestamp,
            "browsers": list(self.drivers.keys()),
            "results": self.results
        }

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)

            print(f"\n💾 Результаты сохранены в файл: {filename}")
        except Exception as e:
            print(f"❌ Ошибка при сохранении файла: {e}")

    def generate_summary(self):
        """Сгенерировать сводный отчет"""
        if not self.results:
            print("❌ Нет данных для отчета")
            return

        print(f"\n{'=' * 50}")
        print("📈 СВОДНЫЙ ОТЧЕТ: CHROME vs EDGE")
        print(f"{'=' * 50}")

        total_elements = 0
        found_elements_chrome = 0
        found_elements_edge = 0

        for site in self.results:
            print(f"\n🌐 {site['site_name']}:")

            chrome_elements = site['browser_results'].get('chrome', [])
            edge_elements = site['browser_results'].get('edge', [])

            chrome_found = sum(1 for elem in chrome_elements if elem.get('status') == 'found')
            edge_found = sum(1 for elem in edge_elements if elem.get('status') == 'found')

            total_elements += len(chrome_elements)
            found_elements_chrome += chrome_found
            found_elements_edge += edge_found

            print(f"   Chrome: {chrome_found}/{len(chrome_elements)} элементов найдено")
            print(f"   Edge: {edge_found}/{len(edge_elements)} элементов найдено")

        if total_elements > 0:
            success_rate_chrome = (found_elements_chrome / total_elements) * 100
            success_rate_edge = (found_elements_edge / total_elements) * 100

            print(f"\n📊 ОБЩАЯ СТАТИСТИКА:")
            print(f"   Chrome: {found_elements_chrome}/{total_elements} ({success_rate_chrome:.1f}%)")
            print(f"   Edge: {found_elements_edge}/{total_elements} ({success_rate_edge:.1f}%)")

            if success_rate_chrome > success_rate_edge:
                print(f"   🏆 Chrome показал лучший результат!")
            elif success_rate_edge > success_rate_chrome:
                print(f"   🏆 Edge показал лучший результат!")
            else:
                print(f"   ⚖️ Оба браузера показали одинаковый результат!")

    def close_browsers(self):
        """Закрыть все браузеры"""
        print("\n🔄 Закрываем браузеры...")
        for name, driver in self.drivers.items():
            try:
                driver.quit()
                print(f"✅ {name.capitalize()} браузер закрыт")
            except:
                print(f"⚠️ Не удалось закрыть {name} браузер")


def main():
    checker = AdvancedElementChecker()

    try:
        checker.setup_browsers()
        if checker.drivers:  # Проверяем что браузеры запустились
            checker.check_elements_advanced()
            checker.compare_browsers()
            checker.generate_summary()
            checker.save_results()
        else:
            print("❌ Не удалось запустить браузеры для тестирования")

    except Exception as e:
        print(f"❌ Произошла ошибка: {e}")

    finally:
        checker.close_browsers()
        print("\n🎉 Проверка завершена!")


if __name__ == "__main__":
    main()

