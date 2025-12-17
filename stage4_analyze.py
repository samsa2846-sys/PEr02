"""
Этап 4: Анализ результатов поиска
Анализирует результаты поиска и выводит 3 предложения анализа
"""

import os
import sys
import logging
from pathlib import Path
from typing import List, Dict

# Исправление кодировки для Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Добавляем текущую директорию в путь
sys.path.insert(0, str(Path(__file__).parent))

from yandex_embeddings import YandexEmbedder
import weaviate
from weaviate.classes.init import AdditionalConfig, Timeout
from weaviate.classes.query import MetadataQuery
from dotenv import load_dotenv

load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.WARNING,  # Уменьшаем уровень логирования для чистого вывода
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WeaviateCloudStore:
    """Класс для работы с Weaviate Cloud"""
    
    def __init__(self, embedder: YandexEmbedder, class_name: str = "Documents"):
        """Инициализация Weaviate Cloud Store"""
        self.embedder = embedder
        self.class_name = class_name
        
        weaviate_url = os.getenv("WEAVIATE_URL")
        weaviate_api_key = os.getenv("WEAVIATE_API_KEY")
        
        if not weaviate_url:
            raise ValueError("Не указан WEAVIATE_URL в .env файле")
        if not weaviate_api_key:
            raise ValueError("Не указан WEAVIATE_API_KEY в .env файле")
        
        try:
            self.client = weaviate.connect_to_weaviate_cloud(
                cluster_url=weaviate_url,
                auth_credentials=weaviate.auth.AuthApiKey(weaviate_api_key),
                additional_config=AdditionalConfig(
                    timeout=Timeout(init=10, query=45, insert=120)
                )
            )
            
            if not self.client.is_ready():
                raise ConnectionError("Weaviate не готов")
                
        except Exception as e:
            logger.error(f"Ошибка подключения к Weaviate Cloud: {e}")
            raise
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """Поиск похожих документов"""
        try:
            query_embedding = self.embedder.embed_text(query)
            collection = self.client.collections.get(self.class_name)
            
            results = collection.query.near_vector(
                near_vector=query_embedding,
                limit=top_k,
                return_metadata=MetadataQuery(distance=True)
            )
            
            formatted_results = []
            for obj in results.objects:
                distance = obj.metadata.distance if obj.metadata.distance else 0
                score = 1 - distance
                
                formatted_results.append({
                    "text": obj.properties.get("text", ""),
                    "score": score,
                    "distance": distance,
                    "source": obj.properties.get("source", "unknown"),
                    "filename": obj.properties.get("filename", "unknown"),
                    "doc_id": obj.properties.get("doc_id", -1)
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Ошибка при поиске: {e}")
            return []
    
    def close(self):
        """Закрывает соединение"""
        if hasattr(self, 'client'):
            self.client.close()


def perform_search_and_analyze():
    """Выполняет поиск и анализирует результаты"""
    print("=" * 80)
    print("ЭТАП 4: АНАЛИЗ РЕЗУЛЬТАТОВ ПОИСКА")
    print("=" * 80)
    print()
    
    try:
        # Инициализация
        print("🔄 Инициализация системы...")
        embedder = YandexEmbedder()
        store = WeaviateCloudStore(embedder=embedder)
        print("✅ Система инициализирована")
        print()
        
        # Запросы
        query1 = "ЭЦП"  # Точный термин
        query2 = "электронная цифровая подпись"  # Синоним
        
        print("🔍 Выполнение поисковых запросов...")
        print(f"   → Запрос 1 (точный термин): '{query1}'")
        results1 = store.search(query1, top_k=3)
        
        print(f"   → Запрос 2 (синоним): '{query2}'")
        results2 = store.search(query2, top_k=3)
        print()
        
        # Получаем лучшие результаты
        best_score1 = results1[0]['score'] if results1 else 0
        best_score2 = results2[0]['score'] if results2 else 0
        
        # Анализ
        print("=" * 80)
        print("📊 РЕЗУЛЬТАТЫ ПОИСКА")
        print("=" * 80)
        print()
        print(f"Запрос 1 ('{query1}'):")
        print(f"   Лучший score: {best_score1:.4f} ({best_score1 * 100:.1f}%)")
        if results1:
            print(f"   Найденный документ: {results1[0]['filename']}")
            print(f"   Текст: {results1[0]['text'][:80]}...")
        print()
        
        print(f"Запрос 2 ('{query2}'):")
        print(f"   Лучший score: {best_score2:.4f} ({best_score2 * 100:.1f}%)")
        if results2:
            print(f"   Найденный документ: {results2[0]['filename']}")
            print(f"   Текст: {results2[0]['text'][:80]}...")
        print()
        
        # Сравнение
        score_diff = abs(best_score1 - best_score2)
        same_doc = results1 and results2 and results1[0]['doc_id'] == results2[0]['doc_id']
        
        print("=" * 80)
        print("📈 СРАВНЕНИЕ")
        print("=" * 80)
        print(f"Разница в score: {score_diff:.4f}")
        print(f"Найден один и тот же документ: {'Да' if same_doc else 'Нет'}")
        print()
        
        # Определяем, поняла ли система семантику
        semantic_understood = False
        if best_score2 > 0.5:  # Если синоним показал score > 50%
            semantic_understood = True
        
        print("=" * 80)
        print("🔍 АНАЛИЗ (3 ПРЕДЛОЖЕНИЯ)")
        print("=" * 80)
        print()
        
        # Предложение 1: Сравнение scores
        print("1. ", end="")
        if best_score1 > 0.7:
            if best_score2 > 0.6:
                print(f"Точный поиск по термину '{query1}' показал высокий score {best_score1:.2%}, "
                      f"а синоним '{query2}' также продемонстрировал хороший результат {best_score2:.2%}, "
                      f"что говорит о хорошем семантическом понимании системы и способности находить релевантные документы по смыслу.")
            elif best_score2 > 0.4:
                print(f"Точный поиск по термину '{query1}' показал высокий score {best_score1:.2%}, "
                      f"но синоним '{query2}' дал более низкий результат {best_score2:.2%}, "
                      f"что указывает на ограниченное семантическое понимание - система лучше работает с точными совпадениями терминов.")
            else:
                print(f"Точный поиск по термину '{query1}' показал высокий score {best_score1:.2%}, "
                      f"однако синоним '{query2}' показал низкий результат {best_score2:.2%}, "
                      f"что говорит о том, что система в основном полагается на точное совпадение слов, а не на семантическое понимание.")
        elif best_score1 > 0.5:
            print(f"Оба запроса показали умеренные результаты: точный термин '{query1}' - {best_score1:.2%}, "
                  f"синоним '{query2}' - {best_score2:.2%}, "
                  f"что может указывать на необходимость улучшения качества эмбеддингов или настройки параметров поиска.")
        else:
            print(f"Оба запроса показали низкие результаты: точный термин '{query1}' - {best_score1:.2%}, "
                  f"синоним '{query2}' - {best_score2:.2%}, "
                  f"что требует пересмотра стратегии индексации документов и создания эмбеддингов.")
        
        print()
        
        # Предложение 2: Семантическое понимание
        print("2. ", end="")
        if semantic_understood:
            if same_doc:
                print(f"Система успешно нашла релевантные документы для синонима '{query2}' с score {best_score2:.2%}, "
                      f"причем это тот же документ, что и для точного термина '{query1}', "
                      f"что подтверждает способность векторного поиска понимать смысловую близость терминов и находить документы по семантике, а не только по точному совпадению слов.")
            else:
                print(f"Система успешно нашла релевантные документы для синонима '{query2}' с score {best_score2:.2%}, "
                      f"что подтверждает способность векторного поиска понимать смысловую близость терминов, "
                      f"хотя найденные документы отличаются от результатов точного поиска, что может указывать на разные аспекты темы.")
        else:
            print(f"Система не смогла эффективно найти релевантные документы для синонима '{query2}' (score {best_score2:.2%}), "
                  f"что указывает на ограниченное семантическое понимание - модель эмбеддингов Yandex, возможно, "
                  f"недостаточно хорошо улавливает семантическую связь между аббревиатурой и её полной формой в данном контексте.")
        
        print()
        
        # Предложение 3: Рекомендации по улучшению
        print("3. ", end="")
        recommendations = []
        
        # Рекомендации по чанкам
        if best_score1 < 0.7 or best_score2 < 0.6:
            recommendations.append("уменьшить размер чанков до 150-200 символов для более точного попадания в релевантные фрагменты текста")
        
        # Рекомендации по TOP_K
        if len(results1) < 3 or len(results2) < 3:
            recommendations.append("увеличить TOP_K до 5-7 для более полного покрытия релевантных документов")
        elif best_score2 < best_score1 - 0.1:
            recommendations.append("увеличить TOP_K до 5-7, чтобы синоним мог найти больше релевантных вариантов")
        
        # Общие рекомендации
        if best_score2 < 0.5:
            recommendations.append("рассмотреть использование модели 'text-search-query' для запросов вместо 'text-search-doc'")
        
        if not recommendations:
            recommendations.append("текущие настройки работают хорошо, но можно экспериментировать с уменьшением размера чанков до 200 символов и увеличением TOP_K до 5 для более точного поиска")
        
        print(f"Для улучшения результатов поиска рекомендуется: {', '.join(recommendations)}; "
              f"также стоит добавить препроцессинг текста (нормализация, удаление стоп-слов) и рассмотреть гибридный поиск "
              f"(комбинация векторного поиска с поиском по ключевым словам) для лучшего баланса между точностью и полнотой результатов.")
        
        print()
        
        # Итоговая информация
        print("=" * 80)
        print("✅ АНАЛИЗ ЗАВЕРШЕН")
        print("=" * 80)
        print()
        print("📊 ИТОГОВАЯ СВОДКА:")
        print(f"   • Score точного термина: {best_score1:.4f} ({best_score1 * 100:.1f}%)")
        print(f"   • Score синонима: {best_score2:.4f} ({best_score2 * 100:.1f}%)")
        print(f"   • Разница: {score_diff:.4f}")
        print(f"   • Семантика понята: {'Да' if semantic_understood else 'Нет'}")
        print(f"   • Один документ: {'Да' if same_doc else 'Нет'}")
        print()
        
        print("=" * 80)
        print("📸 ИНСТРУКЦИЯ ДЛЯ СКРИНШОТА:")
        print("=" * 80)
        print("1. Сделайте скриншот этого окна (весь вывод)")
        print("2. Особенно важны разделы:")
        print("   - 'РЕЗУЛЬТАТЫ ПОИСКА'")
        print("   - 'СРАВНЕНИЕ'")
        print("   - 'АНАЛИЗ (3 ПРЕДЛОЖЕНИЯ)'")
        print("   - 'ИТОГОВАЯ СВОДКА'")
        print("3. Сохраните скриншот как 'анализ_результатов.png'")
        print("=" * 80)
        
        store.close()
        return True
        
    except Exception as e:
        print()
        print("=" * 80)
        print("❌ ОШИБКА ПРИ АНАЛИЗЕ")
        print("=" * 80)
        print(f"Ошибка: {e}")
        print()
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print()
    print("Начало выполнения Этапа 4...")
    print()
    
    success = perform_search_and_analyze()
    
    if success:
        print()
        print("✅ Этап 4 выполнен успешно!")
        print("📁 Не забудьте сделать скриншот анализа результатов")
    else:
        print()
        print("❌ Этап 4 не выполнен. Проверьте ошибки выше.")
        sys.exit(1)

