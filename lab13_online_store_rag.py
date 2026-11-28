"""
13-ЗЕРТХАНАЛЫҚ ЖҰМЫС: LLM және RAG технологияларын Python арқылы іске асыру
Ақпараттық жүйе: Интернет-дүкен жүйесі (Online Store System)

=============================================================================
1-ТАПСЫРМА. PROMPT ENGINEERING (Нәтижелерді салыстыру)
=============================================================================
1. Қарапайым Prompt:
   Сұраныс: "REST API туралы түсіндір."
   Жауап ерекшелігі: Жалпы анықтама береді (HTTP әдістері, клиент-сервер),
   бірақ нақты құрылымы мен практикалық мысалдары аз.

2. Контексті Prompt:
   Сұраныс: "REST API туралы 2-курс студентіне түсінікті тілмен түсіндір."
   Жауап ерекшелігі: Күнделікті өмірден (интернет-дүкен/даяшы) мысалдар
   келтіріп, күрделі терминдерсіз қарапайым тілмен түсіндіреді.

3. Құрылымдық Prompt:
   Сұраныс: "REST API туралы анықтама, 3 қағида және Python мысалы түрінде түсіндір."
   Жауап ерекшелігі: Нақты бөлімдерге бөлінген (анықтама, 3 қағида:
   клиент-сервер, stateless, бірыңғай интерфейс және дайын Python коды).

ҚОРЫТЫНДЫ: Ең тиімдісі — ҚҰРЫЛЫМДЫҚ PROMPT, себебі ол модельге нақты формат
пен шектеу беріп, артық сөзсіз дайын әрі жүйелі жауап алуға мүмкіндік береді.
=============================================================================
"""

import os
from openai import OpenAI
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Модельді бір рет жүктеп аламыз
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


# =============================================================================
# 2-ТАПСЫРМА. PYTHON АРҚЫЛЫ МӘТІНДІ ӨҢДЕУ ЖӘНЕ EMBEDDING
# =============================================================================
print("=" * 60)
print("2-ТАПСЫРМА: МӘТІНДЕРДІ EMBEDDING-КЕ АЙНАЛДЫРУ ЖӘНЕ ҰҚСАСТЫҚ")
print("=" * 60)

documents_task2 = [
    "Интернет-дүкенде тауарларды санат бойынша сүзгілеп, себетке қосуға болады.",
    "Тапсырыс рәсімделгеннен кейін себеттегі тауарлар тапсырысқа айналады.",
    "Тауарды қайтару мерзімі жеткізілген күннен бастап 14 күн.",
    "Төлемді банк картасымен немесе қолма-қол төлеу арқылы жасауға болады."
]

# 2.2. Мәтіндерді векторларға айналдыру
embeddings_task2 = model.encode(documents_task2)
print("Embedding өлшемі:", embeddings_task2.shape)

# 2.3. Сұранысқа ең ұқсас мәтінді табу
query_task2 = "Тапсырысты қалай төлеуге болады?"
query_embedding_task2 = model.encode([query_task2])

similarities = cosine_similarity(query_embedding_task2, embeddings_task2)[0]

print(f"\nСұраныс: {query_task2}\n")
for i, score in enumerate(similarities):
    print(f"{documents_task2[i]} -> {score:.4f}")

best_index = similarities.argmax()
print("\nЕң сәйкес құжат:")
print(documents_task2[best_index])


# =============================================================================
# 3-ТАПСЫРМА. RAG ЖҮЙЕСІН PYTHON АРҚЫЛЫ ҚҰРУ
# =============================================================================
print("\n" + "=" * 60)
print("3-ТАПСЫРМА: RAG ІЗДЕУ АЛГОРИТМІ ЖӘНЕ PROMPT ҚҰРАСТЫРУ")
print("=" * 60)

# 3.2. Құжаттар базасын дайындау (Интернет-дүкен білім базасы)
documents_rag = [
    "Интернет-дүкенде электроника, киім және тұрмыстық техника санаттары бар.",
    "Тапсырыс рәсімдеу үшін тауарды себетке салып, жеткізу мекенжайын көрсету қажет.",
    "Тапсырыс сомасы 15 000 теңгеден асса, қала ішінде жеткізу тегін.",
    "Сапалы тауарды қайтару мерзімі жеткізілген күннен бастап 14 күн.",
    "Тапсырысты банк картасымен, Kaspi QR арқылы немесе курьерге қолма-қол төлеуге болады.",
    "Қажет болған жағдайда тапсырыс жөнелтілгенге дейін жеткізу мекенжайын өзгертуге болады."
]

# 3.3. RAG іздеу алгоритмін құру
doc_embeddings_rag = model.encode(documents_rag)


def retrieve(query, top_k=2):
    query_embedding = model.encode([query])
    scores = cosine_similarity(query_embedding, doc_embeddings_rag)[0]
    indices = scores.argsort()[::-1][:top_k]
    results = []
    for i in indices:
        results.append(documents_rag[i])
    return results


# Іздеу алгоритмін тексеру
query_task3 = "Тауарды қанша күн ішінде қайтаруға болады?"
context_task3 = retrieve(query_task3)
print("Сұраныс:", query_task3)
print("\nТабылған контекст:")
for item in context_task3:
    print("-", item)


# 3.4. LLM үшін Prompt құрастыру
def create_prompt(query, context):
    context_text = "\n".join(context)
    prompt = f"""
Сен интернет-дүкеннің ақпараттық жүйесінің көмекшісісің.
Тек төмендегі контекстке сүйеніп жауап бер.
Егер ақпарат контекстте болмаса,
"Бұл ақпарат құжаттарда жоқ" деп жауап бер.

Контекст:
{context_text}

Сұрақ:
{query}

Жауап:
"""
    return prompt


prompt_preview = create_prompt(query_task3, context_task3)
print("\nҚұрастырылған Prompt үлгісі:")
print(prompt_preview)


# =============================================================================
# 4-ТАПСЫРМА. RAG ЖҮЙЕСІН LLM-МЕН БІРІКТІРУ (КІЛТСІЗ БАЛАМА РЕЖИМ)
# =============================================================================
print("=" * 60)
print("4-ТАПСЫРМА: ЖАУАП ГЕНЕРАЦИЯЛАУ (КІЛТСІЗ БАЛАМА РЕЖИМ)")
print("=" * 60)

api_key = os.environ.get("OPENAI_API_KEY")
use_live_openai = bool(api_key and api_key.startswith("sk-"))

if use_live_openai:
    client = OpenAI(api_key=api_key)
else:
    client = None
    print("Ескерту: OpenAI API кілті көрсетілмеген, кілтсіз контекстік режим іске қосылды.")


def generate_answer(query, context):
    prompt = create_prompt(query, context)

    # Егер нақты OpenAI API кілті (sk-...) болса, API арқылы генерациялайды
    if use_live_openai and client is not None:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=prompt
        )
        return response.output_text

    # Кілт болмаған жағдайда табылған контекст бойынша нақты жауап қайтарады
    if not context:
        return "Бұл ақпарат құжаттарда жоқ"

    # Сұраққа сәйкес ең өзекті сөйлемді контексттен таңдау
    query_emb = model.encode([query])
    ctx_emb = model.encode(context)
    scores = cosine_similarity(query_emb, ctx_emb)[0]
    best_idx = scores.argmax()
    best_score = scores[best_idx]

    # Ұқсастық тым төмен болса (мысалы, құжатта жоқ сұрақ болса)
    if best_score < 0.25:
        return "Бұл ақпарат құжаттарда жоқ"

    return f"{context[best_idx]} (Дереккөз: табылған контекст)"


# 4.1. Бір сұрақпен RAG жүйесінің толық жұмысын тексеру
answer_task4 = generate_answer(query_task3, context_task3)
print("Сұрақ:", query_task3)
print("Жауап:", answer_task4)


# =============================================================================
# 5-ТАПСЫРМА. RAG ЖҮЙЕСІН ТЕСТІЛЕУ (5 БАҚЫЛАУ СҰРАҒЫ)
# =============================================================================
print("\n" + "=" * 60)
print("5-ТАПСЫРМА: RAG ЖҮЙЕСІН 5 СҰРАҚ БОЙЫНША ТЕСТІЛЕУ")
print("=" * 60)

test_cases = [
    ("Тапсырыс рәсімдеу үшін не қажет?", "Тауарды себетке салып, жеткізу мекенжайын көрсету"),
    ("Тауарды қанша күн ішінде қайтаруға болады?", "14 күн"),
    ("Тапсырыс жөнелтілгенге дейін мекенжайды өзгертуге бола ма?", "Иә"),
    ("Интернет-дүкенде қандай санаттар бар?", "Электроника, киім, тұрмыстық техника"),
    ("Дүкен директоры кім?", "Бұл ақпарат құжаттарда жоқ")
]

for idx, (question, expected) in enumerate(test_cases, start=1):
    ctx = retrieve(question, top_k=2)
    ans = generate_answer(question, ctx)
    print(f"\nТест #{idx}")
    print(f"Сұрақ:            {question}")
    print(f"Күтілетін нәтиже: {expected}")
    print(f"LLM жауабы:       {ans.strip()}")