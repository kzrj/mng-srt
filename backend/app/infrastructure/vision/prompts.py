RECOGNITION_SYSTEM = """
Ты - эксперт по распознаванию товаров на полках магазинов.
Отвечай ТОЛЬКО валидным JSON без пояснений и markdown блоков.
""".strip()

RECOGNITION_USER = """
Посмотри на фото полки магазина.

Для каждого уникального товара определи:
- brand: бренд (строка или null)
- product_name: название товара (строка или null)
- category: категория (молочное / шоколад / бытхимия / напитки / снеки / другое)
- total_facings: сколько единиц видно на полке (целое число)
- shelf_level: уровень полки (top / middle / bottom)
- confidence: уверенность распознавания (high / medium / low)

Верни JSON строго в этом формате:
{
  "photo_quality": "good",
  "photo_issues": [],
  "products": [
    {
      "brand": "Milka",
      "product_name": "шоколад молочный 100г",
      "category": "шоколад",
      "total_facings": 4,
      "shelf_level": "middle",
      "confidence": "high"
    }
  ]
}
""".strip()
