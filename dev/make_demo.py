"""Writes a fake interview history of an invented person, for screenshots and tests.

usage: python dev/make_demo.py <folder> [--count 24] [--name Ana] [--pick rag,flash_sale,slow_page]
       python dev/make_demo.py <folder> --month 2026-12 [--name Ana]

--pick keeps one interview of each scenario, in that order, from the oldest to the newest.
--month writes twenty different interviews in that month, with English and technical level going up
(texts and plan in dev/month_texts.py).
The demo folder of the repository: python dev/make_demo.py demo --month 2026-12

Offline. Does not read or write the user's config. Only replaces reports that it made itself.
"""
import argparse
import inspect
import json
import os
import random
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
PREFIX = "english-tech-interview-"
MARK = '"demo": true'


def T(en, pt):
    return {"en": en, "pt": pt}


def C(turn, said, correct, kind, pattern, en, pt, stt=False):
    return {"turn": turn, "said": said, "correct": correct, "kind": kind, "pattern": pattern,
            "maybe_stt": stt, "why": T(en, pt)}


def Q(turn, kind, question, answer, score, good, wrong, missing, better):
    return {"turn": turn, "kind": kind, "question": question, "answer": answer, "score": score,
            "good": good, "wrong": wrong, "missing": missing, "better_answer": better}


def V(term, en, pt, example):
    return {"term": term, "meaning": T(en, pt), "example": example}


def S(topic_en, topic_pt, en, pt):
    return {"topic": T(topic_en, topic_pt), "why": T(en, pt)}


# Words that are hard to hear for Brazilian speakers: what was heard, how to say it, tip.
SOUNDS = {
    "throughput": ("true put", "THROO-put /ˈθruːpʊt/", "Put the tip of your tongue between your teeth for the first sound.", "Coloque a ponta da língua entre os dentes no primeiro som; não é um \"t\"."),
    "three": ("tree", "THREE /θriː/", "Blow air with your tongue between your teeth, then go to the \"r\".", "Sopre com a língua entre os dentes e só depois passe para o \"r\"."),
    "thirty": ("dirty", "THUR-tee /ˈθɜːrti/", "Start with a soft, breathy \"th\" and no voice.", "Comece com um \"th\" soprado, sem vibrar a voz."),
    "queue": ("kay", "KYOO /kjuː/", "Say it like the letter Q.", "Pronuncie como a letra Q em inglês."),
    "cache": ("catch", "KASH /kæʃ/", "End with a soft \"sh\", not \"tch\".", "Termine com \"sh\" suave, como em \"cash\", sem o \"t\"."),
    "worked": (None, "WURKT /wɜːrkt/", "One syllable: the ending is a short \"t\".", "Uma sílaba só: o final é um \"t\" curto, sem \"i\" no meio."),
    "height": ("eight", "HAYT /haɪt/", "Breathe out on the first sound.", "Solte o ar no começo, como no \"r\" de \"rato\" bem suave."),
    "latency": ("late and see", "LAY-ten-see /ˈleɪtənsi/", "Stress the first syllable.", "A sílaba forte é a primeira."),
    "idempotent": ("item potent", "eye-DEM-puh-tent /ˌaɪdəmˈpoʊtənt/", "Start with \"eye\" and keep the other vowels short.", "Comece com \"ai\" e deixe as outras vogais curtas."),
    "deploy": ("the boy", "dih-PLOY /dɪˈplɔɪ/", "Stress the second syllable and release the \"p\" clearly.", "A força é na segunda sílaba; solte bem o \"p\"."),
    "rollback": ("robot", "ROHL-bak /ˈroʊlbæk/", "Keep the \"l\" and close the final \"k\" without adding a vowel.", "Mantenha o \"l\" e feche o \"k\" final sem acrescentar \"i\"."),
    "thread": ("tread", "THRED /θred/", "Tongue between the teeth before the \"r\".", "Língua entre os dentes antes do \"r\"."),
    "schema": ("shema", "SKEE-muh /ˈskiːmə/", "It starts with \"sk\".", "Começa com som de \"sk\", não de \"sh\"."),
    "bundle": ("bando", "BUN-dul /ˈbʌndəl/", "Finish with the tongue on the ridge behind your teeth.", "Termine com a língua atrás dos dentes; o \"l\" não vira \"u\"."),
    "browser": ("brother", "BROW-zer /ˈbraʊzər/", "The \"s\" sounds like a \"z\".", "O \"s\" soa como \"z\"."),
    "budget": ("bucket", "BUJ-it /ˈbʌdʒɪt/", "The middle sound is like the \"j\" in \"job\".", "O som do meio é como o \"j\" de \"job\"."),
    "think": ("sink", "THINK /θɪŋk/", "Put the tip of your tongue between your teeth and blow.", "Ponta da língua entre os dentes e sopre; não é um \"s\"."),
    "data": ("date", "DAY-tuh /ˈdeɪtə/", "Finish the word with a short, relaxed vowel.", "Termine com uma vogal curta e relaxada."),
    "logs": ("locks", "LOGZ /lɔːɡz/", "Keep the voice on in the last two sounds.", "Mantenha a voz nos dois últimos sons."),
    "leak": ("lick", "LEEK /liːk/", "Make the vowel long.", "Alongue a vogal."),
    "images": ("imagines", "IM-ih-jiz /ˈɪmɪdʒɪz/", "Stress the first syllable.", "A sílaba forte é a primeira."),
    "page": ("pay", "PAYJ /peɪdʒ/", "Close with the \"j\" sound, without an extra vowel.", "Feche com o som de \"j\", sem acrescentar \"i\"."),
    "test": ("tess", "TEST /test/", "Release the final \"t\".", "Solte o \"t\" final."),
    "cost": ("coast", "KOST /kɔːst/", "Use an open vowel and close with both \"s\" and \"t\".", "Vogal aberta e, no final, \"s\" e \"t\" sem \"i\"."),
    "answer": ("an sir", "AN-ser /ˈænsər/", "The \"w\" is silent.", "O \"w\" é mudo."),
}


# ---------------------------------------------------------------- the six interviews
# Turns are (interviewer, candidate) pairs. {name} is the candidate.

def flash_sale():
    return dict(
        scenario="Flash sale checkout", areas=["System design", "Scalability and performance"],
        title=T("System design: flash sale checkout for a sneaker store", "Design de sistemas: checkout de uma venda relâmpago de tênis"),
        summary=T("Your experience with a payment service, then a checkout that must survive two million visitors without overselling.",
                  "Sua experiência com um serviço de pagamentos e, depois, um checkout que precisa aguentar dois milhões de visitantes sem vender além do estoque."),
        tech=["Java", "AWS"],
        turns=[
            ("Hi, I'm glad you could join. Shall we start with something random, or do you have a topic in mind?",
             "Yes, surprise me. I prefer a random topic today."),
            ("Right then. We sell limited sneakers, and our last sale went badly. Before that, tell me a bit about yourself.",
             "Sure. My name is {name} and I work with software since eight years. Currently I am in a payments team, and I am responsible for the checkout service. Before this I did a research about queues for my old company, and I liked very much this kind of problem."),
            ("Tell me about a problem you solved in that checkout service.",
             "Last year we have a problem with duplicated charges. The customers was clicking two times in the pay button because the page was slow. I explain the team that we need an idempotency key, and we did it. After that the complaints dropped a lot, almost to zero."),
            ("Here is our case: ten thousand pairs, two million people in the first minute. How would you stop us from overselling?",
             "Okay, let me think. First I would put a waiting room before the site, for to control how many people enter. Then the stock I would keep in a fast cache, and each reservation have an expiration time. If the person do not pay in five minutes, the pair return to the stock. The throughput in the database it will be much lower like this."),
            ("And where does the order live while the payment is happening?",
             "I would save the order with a pending status and publish a message in a queue. A worker call the payment provider and update the status. In this way the user don't need to wait with the page open. We can show for him a screen that says the payment is processing."),
            ("Now the payment provider starts taking twenty seconds to answer. What happens to your design?",
             "Good question. The queue will grow, but it is not a disaster if the reservation is longer. I would increase the number of workers until the limit of the provider. Also I would put a timeout and a retry, but the retry need to be idempotent. Depends of the provider, we can ask if the payment already exist before to try again."),
            ("Fair enough. When would you accept eventual consistency here?",
             "For the product page is fine if the number is a little old. For the reservation it is not fine, because we cannot sell the same pair for two persons. So I want strong consistency only in this point, and in the rest I can relax."),
            ("How do you make an operation idempotent, in general?",
             "You give to each request a unique key and you save the result. If the same key arrive again, you return the saved result and you don't execute another time. The difficult part is when the first one is still running, so I would lock the key."),
            ("That's all from me. Anything you would like to ask?",
             "Yes, how is the team organised? Okay, thank you. I think we can finish the interview here."),
        ],
        corrections=[
            C("C2", "I work with software since eight years", "I have worked with software for eight years", "grammar", "verb tense", "Use the present perfect with \"for\" when something is still true.", "Use o present perfect com \"for\" para algo que continua até hoje."),
            C("C2", "I did a research about queues", "I did some research on queues", "vocabulary", "plural or countable", "\"Research\" is uncountable and takes \"on\".", "\"Research\" é incontável e pede a preposição \"on\"."),
            C("C2", "I liked very much this kind of problem", "I really liked this kind of problem", "grammar", "word order", "Do not put \"very much\" between the verb and its object.", "Não coloque \"very much\" entre o verbo e o objeto."),
            C("C3", "Last year we have a problem", "Last year we had a problem", "grammar", "verb tense", "\"Last year\" asks for the past.", "\"Last year\" pede o passado."),
            C("C3", "The customers was clicking two times in the pay button", "Customers were clicking twice on the pay button", "grammar", "agreement", "Plural subject takes \"were\"; you click \"on\" a button.", "Sujeito no plural pede \"were\"; em inglês se clica \"on\" o botão."),
            C("C3", "I explain the team that we need an idempotency key", "I explained to the team that we needed an idempotency key", "grammar", "verb form", "You explain something to someone, here in the past.", "Em inglês se diz \"explain something to someone\", aqui no passado."),
            C("C4", "for to control how many people enter", "to control how many people get in", "grammar", "preposition", "Purpose uses \"to\" alone.", "Para indicar finalidade, use só \"to\"."),
            C("C4", "each reservation have an expiration time", "each reservation has an expiration time", "grammar", "agreement", "\"Each\" takes a singular verb.", "\"Each\" pede verbo no singular."),
            C("C4", "If the person do not pay in five minutes, the pair return to the stock", "If the person does not pay within five minutes, the pair goes back into stock", "grammar", "agreement", "Third person singular needs \"does\" and \"goes\".", "A terceira pessoa do singular pede \"does\" e \"goes\"."),
            C("C4", "The throughput in the database it will be much lower", "The load on the database will be much lower", "grammar", "sentence structure", "Do not repeat the subject with \"it\"; \"load\" is the word you wanted.", "Não repita o sujeito com \"it\"; a palavra que você queria era \"load\"."),
            C("C5", "A worker call the payment provider and update the status", "A worker calls the payment provider and updates the status", "grammar", "agreement", "Add \"-s\" for a singular subject.", "Acrescente \"-s\" com sujeito no singular."),
            C("C5", "the user don't need to wait", "the user doesn't need to wait", "grammar", "agreement", "\"The user\" takes \"doesn't\".", "\"The user\" pede \"doesn't\"."),
            C("C5", "We can show for him a screen", "We can show them a screen", "grammar", "preposition", "\"Show\" takes the person directly, without \"for\".", "\"Show\" recebe a pessoa direto, sem \"for\"."),
            C("C6", "the retry need to be idempotent", "the retry needs to be idempotent", "grammar", "agreement", "Singular subject: \"needs\".", "Sujeito no singular: \"needs\"."),
            C("C6", "Depends of the provider", "Depending on the provider", "grammar", "missing subject", "English needs a subject, and the preposition is \"on\".", "O inglês precisa de sujeito, e a preposição é \"on\"."),
            C("C6", "if the payment already exist before to try again", "whether the payment already exists before trying again", "grammar", "verb form", "After \"before\", use the \"-ing\" form.", "Depois de \"before\", use a forma em \"-ing\"."),
            C("C7", "For the product page is fine", "For the product page it is fine", "grammar", "missing subject", "Keep the subject \"it\".", "Não omita o sujeito \"it\"."),
            C("C7", "for two persons", "to two people", "vocabulary", "word choice", "You sell something \"to\" someone, and the plural is \"people\".", "Vende-se \"to\" alguém, e o plural usual é \"people\"."),
            C("C8", "You give to each request a unique key", "You give each request a unique key", "grammar", "preposition", "No \"to\" when the person or thing comes first.", "Sem \"to\" quando o destinatário vem primeiro."),
            C("C8", "you don't execute another time", "you don't run it again", "natural", "collocation", "\"Run it again\" is how engineers say it.", "Na prática, se diz \"run it again\"."),
        ],
        questions=[
            Q("I2", "intro", T("Tell me a bit about yourself.", "Fale um pouco sobre você."), T("Eight years in software, now on a payments checkout service.", "Oito anos em software, hoje no serviço de checkout de um time de pagamentos."), None, [], [], [],
              "I've been building software for eight years. Today I own the checkout service in a payments team, so reliability is a big part of my day."),
            Q("I3", "experience", T("A problem you solved in your checkout service.", "Um problema que você resolveu no seu serviço de checkout."), T("Duplicate charges from double clicks, fixed with an idempotency key.", "Cobranças duplicadas por duplo clique, resolvidas com chave de idempotência."), 7,
              [T("A real problem, a clear cause and the right fix.", "Um problema real, com causa clara e a correção certa.")], [],
              [T("How you measured the result and what happens with concurrent requests.", "Como você mediu o resultado e o que acontece com requisições simultâneas.")],
              "Customers were double clicking the pay button, so some were charged twice. I proposed an idempotency key per payment attempt. We stored it with the result, and duplicate charges almost disappeared."),
            Q("I4", "case", T("Ten thousand pairs and two million visitors: how do you avoid overselling?", "Dez mil pares e dois milhões de visitantes: como evitar vender além do estoque?"), T("A waiting room, stock reservations with expiry in a fast store, and payment through a queue with a pending order.", "Sala de espera, reservas de estoque com expiração em um armazenamento rápido e pagamento via fila com pedido pendente."), 6,
              [T("Waiting room and expiring reservations are the right core.", "Sala de espera e reservas com expiração são o núcleo certo.")],
              [T("A cache alone does not guarantee stock: the decrement must be atomic and durable.", "Um cache sozinho não garante o estoque: o decremento precisa ser atômico e durável.")],
              [T("Numbers for how many people to let in, and what happens if the cache node fails.", "Números de quantas pessoas deixar entrar e o que acontece se o nó de cache cair.")],
              "I'd protect the site with a waiting room first. Then I'd reserve stock with an atomic decrement and a five minute expiry. The order is saved as pending, and a worker handles the payment. If it expires, the pair goes back into stock."),
            Q("I7", "concept", T("When would you accept eventual consistency here?", "Quando você aceitaria consistência eventual aqui?"), T("On the product page yes, on the reservation no.", "Na página do produto sim, na reserva não."), 7,
              [T("You separated the two paths clearly.", "Você separou bem os dois caminhos.")], [], [T("What the customer sees when the page is out of date.", "O que o cliente vê quando a página está desatualizada.")],
              "The product page can be a little stale, and that's fine. The reservation can't, because we must never sell the same pair twice."),
            Q("I8", "concept", T("How do you make an operation idempotent?", "Como tornar uma operação idempotente?"), T("A unique key per request, the result stored and returned on repeats, and a lock while it runs.", "Uma chave única por requisição, o resultado salvo e devolvido nas repetições e um lock durante a execução."), 8,
              [T("Complete, including the in-progress case.", "Completa, inclusive o caso em andamento.")], [], [T("How long to keep the keys.", "Por quanto tempo guardar as chaves.")],
              "I give every request a unique key and store the result. A repeat gets the stored result. While the first one is still running, the key is locked."),
        ],
        strengths=[T("You organised the design in steps: \"First I would put a waiting room\".", "Você organizou o design em etapas: \"First I would put a waiting room\"."),
                   T("You asked a question back at the end: \"how is the team organised?\"", "Você devolveu uma pergunta no final: \"how is the team organised?\"")],
        vocabulary=[V("to oversell", "to sell more than you have", "vender mais do que há em estoque", "We must never oversell a limited product."),
                    V("to hold stock", "to reserve items for a short time", "reservar itens por um tempo curto", "We hold the stock for five minutes."),
                    V("to let in", "to allow people to enter", "deixar entrar", "The waiting room lets in one thousand people at a time."),
                    V("to back up", "to pile up in a queue", "acumular na fila", "Messages back up when the provider is slow."),
                    V("stale", "old and no longer accurate", "desatualizado", "A slightly stale count is fine on the product page.")],
        study=[S("Atomic stock reservation", "Reserva atômica de estoque", "Your design depends on it and you only mentioned a cache.", "Seu design depende disso, e você só mencionou um cache."),
               S("Circuit breakers", "Circuit breakers", "A slow payment provider was the twist.", "O provedor de pagamento lento foi a virada do caso.")],
        sounds=["throughput", "queue", "cache", "idempotent", "three"],
        range_quote="it is not a disaster if the reservation is longer", flow_quote="Okay, let me think", talk_quote="Good question", link_quote="In this way",
    )


def deadlocks():
    return dict(
        scenario="Deadlocks at month end", areas=["Databases", "Backend development"],
        title=T("Databases: deadlocks at month end in an accounting platform", "Bancos de dados: deadlocks no fechamento do mês em uma plataforma contábil"),
        summary=T("A legacy service you maintained, then invoices that fail with deadlocks when everyone closes the month.",
                  "Um serviço legado que você manteve e, depois, notas fiscais que falham com deadlock quando todos fecham o mês."),
        tech=["PostgreSQL", "Java"],
        turns=[
            ("Good to see you. Do you have something in mind today, or shall I pick?", "You can pick. Something about database would be nice."),
            ("Let's do that. We run accounting software for small companies. First, introduce yourself.",
             "Hello, I am {name}. I am backend developer and I have experience with relational database. Actually I work in a team of six persons and we maintain a system what is very old."),
            ("What was the hardest thing you had to change in that old system?",
             "It was the billing module. Nobody want to touch in it because it don't have tests. I began by writing some tests of characterization, and after I extracted the tax rules to a separated class. It took me three months, but we never had a incident because of this change."),
            ("Every month end, invoices fail with deadlock errors and reports lock the tables. Where do you start?",
             "I would start looking the logs of the database, because it show which two transactions are blocking each other. Normally the problem is that they update the same tables in different order. So I would make all of them to follow the same order, and I would keep the transactions more short."),
            ("And the reports that lock everything?",
             "For the reports I would use a replica only for reading. The report don't need the data of the last second. If is not possible to have a replica, I would run the heavy reports in the night, or create a summary table that is updated during the day."),
            ("You added automatic retries, and now some invoices are created twice. What now?",
             "Ah, this is because the retry is executing again a operation that was already committed, or the client sent two times. I would put a unique constraint in the number of the invoice, so the database refuse the second one. Also the retry must to happen only when the transaction was rolled back."),
            ("How does an index make a query faster, and when does it hurt?",
             "The index is like the index of a book, you don't need to read all the pages. But it has a cost, because each insert must to update the index too. If you have too much indexes, the writing becomes slow and they use more space in the disk."),
            ("What is a deadlock, in one minute?",
             "It is when the transaction A have a lock that B want, and B have a lock that A want. Neither can continue, so the database kill one of them. The application need to be prepared for this."),
            ("Right, I have what I need. Questions for me?", "How do you handle the month end today? Alright, we can wrap up now, thanks."),
        ],
        corrections=[
            C("C2", "I am backend developer", "I am a backend developer", "grammar", "article", "Jobs need \"a\" or \"an\".", "Profissões pedem \"a\" ou \"an\"."),
            C("C2", "Actually I work in a team of six persons", "Currently I work in a team of six people", "vocabulary", "false friend", "\"Actually\" means \"in fact\", not \"currently\".", "\"Actually\" significa \"na verdade\", e não \"atualmente\"."),
            C("C2", "a system what is very old", "a system that is very old", "grammar", "pronoun", "Use \"that\" or \"which\" to add information about a thing.", "Use \"that\" ou \"which\" para se referir a coisas."),
            C("C3", "Nobody want to touch in it because it don't have tests", "Nobody wanted to touch it because it didn't have tests", "grammar", "agreement", "\"Touch\" has no preposition, and the story is in the past.", "\"Touch\" não leva preposição, e a história está no passado."),
            C("C3", "some tests of characterization", "some characterization tests", "natural", "literal translation", "English puts the describing word first.", "Em inglês, a palavra que qualifica vem antes."),
            C("C3", "after I extracted the tax rules to a separated class", "then I extracted the tax rules into a separate class", "vocabulary", "word choice", "The adjective is \"separate\"; you extract \"into\".", "O adjetivo é \"separate\", e se extrai \"into\" algo."),
            C("C3", "we never had a incident", "we never had an incident", "grammar", "article", "\"An\" before a vowel sound.", "Use \"an\" antes de som de vogal."),
            C("C4", "I would start looking the logs of the database", "I would start by looking at the database logs", "grammar", "preposition", "You start \"by\" doing and look \"at\" something.", "Começa-se \"by\" fazendo e olha-se \"at\" algo."),
            C("C4", "because it show which two transactions", "because they show which two transactions", "grammar", "agreement", "\"Logs\" is plural.", "\"Logs\" está no plural."),
            C("C4", "make all of them to follow the same order", "make all of them follow the same order", "grammar", "verb form", "After \"make\" there is no \"to\".", "Depois de \"make\" não vai \"to\"."),
            C("C4", "keep the transactions more short", "keep the transactions shorter", "grammar", "comparative", "Short adjectives take \"-er\".", "Adjetivos curtos fazem o comparativo com \"-er\"."),
            C("C5", "The report don't need", "The report doesn't need", "grammar", "agreement", "Singular subject.", "Sujeito no singular."),
            C("C5", "If is not possible to have a replica", "If it is not possible to have a replica", "grammar", "missing subject", "English needs \"it\".", "O inglês exige o \"it\"."),
            C("C5", "run the heavy reports in the night", "run the heavy reports at night", "grammar", "preposition", "The expression is \"at night\".", "A expressão é \"at night\"."),
            C("C6", "executing again a operation", "executing an operation again", "grammar", "word order", "\"Again\" goes after the object.", "\"Again\" vai depois do objeto."),
            C("C6", "so the database refuse the second one", "so the database refuses the second one", "grammar", "agreement", "Singular subject: add \"-s\".", "Sujeito no singular: acrescente \"-s\"."),
            C("C6", "the retry must to happen", "the retry must happen", "grammar", "verb form", "Modals are followed by the base verb.", "Depois de verbo modal vem o verbo sem \"to\"."),
            C("C7", "If you have too much indexes", "If you have too many indexes", "grammar", "plural or countable", "\"Many\" goes with things you can count.", "\"Many\" acompanha o que se pode contar."),
            C("C8", "It is when the transaction A have a lock that B want", "It is when transaction A has a lock that B wants", "grammar", "agreement", "Third person singular needs \"has\" and \"wants\".", "A terceira pessoa pede \"has\" e \"wants\"."),
            C("C8", "The application need to be prepared", "The application needs to be prepared", "grammar", "agreement", "Singular subject: \"needs\".", "Sujeito no singular: \"needs\"."),
        ],
        questions=[
            Q("I2", "intro", T("Introduce yourself.", "Apresente-se."), T("Backend developer in a team of six that maintains an old system.", "Desenvolvimento backend em um time de seis pessoas que mantém um sistema antigo."), None, [], [], [],
              "I'm a backend developer, mostly on relational databases. I work in a team of six, and we look after a system that's been around for a long time."),
            Q("I3", "experience", T("The hardest change in the old system.", "A mudança mais difícil no sistema antigo."), T("Characterization tests first, then the tax rules moved out of the billing module.", "Testes de caracterização primeiro e depois a extração das regras de imposto do módulo de faturamento."), 8,
              [T("A safe, incremental approach with a clear result.", "Uma abordagem segura e incremental, com resultado claro.")], [], [T("The business impact of the change.", "O impacto da mudança para o negócio.")],
              "The billing module had no tests, so nobody wanted to touch it. I wrote characterization tests first, then pulled the tax rules into their own class. It took three months and caused no incidents."),
            Q("I4", "case", T("Deadlocks and locked tables at month end: where do you start?", "Deadlocks e tabelas travadas no fim do mês: por onde começar?"), T("Database logs to find the pair of transactions, a consistent update order, shorter transactions and a replica for reports.", "Logs do banco para achar o par de transações, mesma ordem de atualização, transações mais curtas e uma réplica para relatórios."), 7,
              [T("Diagnosis before solution, and the two classic causes.", "Diagnóstico antes da solução e as duas causas clássicas.")], [],
              [T("Indexes that reduce how many rows are locked.", "Índices que reduzem quantas linhas ficam travadas.")],
              "First I'd read the deadlock details in the database log. Then I'd make every transaction touch tables in the same order and keep them short. Reports would go to a read replica, since they don't need the latest second."),
            Q("I7", "concept", T("How does an index help, and when does it hurt?", "Como um índice ajuda e quando atrapalha?"), T("Like a book index; it slows writes and uses disk.", "Como o índice de um livro; deixa a escrita mais lenta e usa disco."), 6,
              [T("Good analogy and the write cost.", "Boa analogia, com o custo na escrita.")], [], [T("Column order, selectivity and when the planner ignores it.", "Ordem das colunas, seletividade e quando o planejador o ignora.")],
              "An index lets the database jump to the rows instead of scanning everything. The price is slower writes and more disk, so I only keep the ones real queries use."),
            Q("I8", "concept", T("What is a deadlock?", "O que é um deadlock?"), T("Two transactions waiting for each other; the database ends one.", "Duas transações esperando uma pela outra; o banco encerra uma delas."), 7,
              [T("Short and correct.", "Curta e correta.")], [], [T("How to avoid it, in the same answer.", "Como evitar, na mesma resposta.")],
              "Two transactions each hold a lock the other one needs. The database kills one, so the application should be ready to retry it safely."),
        ],
        strengths=[T("You explained a concept with a good image: \"like the index of a book\".", "Você explicou um conceito com uma boa imagem: \"like the index of a book\"."),
                   T("You told a story with a beginning and a result: \"It took me three months\".", "Você contou uma história com começo e resultado: \"It took me three months\".")],
        vocabulary=[V("to hold a lock", "to keep others from changing something", "manter um lock", "The report holds a lock for two minutes."),
                    V("to roll back", "to undo a transaction", "desfazer uma transação", "The database rolled back the second transaction."),
                    V("read replica", "a copy of the database used only for reading", "réplica de leitura", "Reports run on the read replica."),
                    V("legacy code", "old code that is hard to change", "código legado", "We added tests around the legacy code."),
                    V("to carry over", "to move to the next period", "transferir para o próximo período", "Open invoices carry over to the next month.")],
        study=[S("Isolation levels", "Níveis de isolamento", "They decide which locks your transactions take.", "Eles definem quais locks suas transações obtêm."),
               S("Reading query plans", "Leitura de planos de execução", "You did not say how you would find the slow reports.", "Você não disse como encontraria os relatórios lentos.")],
        sounds=["schema", "rollback", "three", "height", "worked", "queue"],
        range_quote="I began by writing some tests", flow_quote="It was the billing module", talk_quote="Ah, this is because", link_quote="so I would",
    )


def pipeline():
    return dict(
        scenario="Friday deployment fear", areas=["DevOps and reliability"],
        title=T("DevOps: releasing a grocery app without the night shift", "DevOps: entregar um app de supermercado sem virar a noite"),
        summary=T("An incident from your own work, then a team that deploys at night and breaks one release in four.",
                  "Um incidente do seu trabalho e, depois, um time que faz deploy à noite e quebra uma a cada quatro releases."),
        tech=["CI/CD", "Kubernetes"],
        turns=[
            ("Hey, good to meet you. Anything you want to focus on today?", "Yes, I would like to practise about DevOps, if it is possible."),
            ("Sure thing. We deliver groceries, and releases hurt. But first, who are you?",
             "I am {name}, software engineer. I am working with DevOps practices for about four years. In my current company I am the person who take care of the pipelines, and I enjoy to automate things."),
            ("Tell me about a release that went wrong.",
             "In March we deployed a version that had a memory leak. Nobody noticed during two hours. The alert was configured, but it was sending to a channel that nobody was looking. Since this day we review the alerts every month, and we did a postmortem without to blame anyone."),
            ("We deploy every two weeks, at night, and one in four releases breaks. You have six months. What do you do?",
             "First I would measure, how many deploys, how long takes, how many fails. Then I would automate the steps that today are manuals. After that I would reduce the size of the releases, because small changes are more easy to test and to find the problem. In the end, we could deploy during the day."),
            ("Why would small releases be safer?",
             "Because if something break, you know that the problem is in few changes. The rollback is also more simple. And the people is not tired, they can react quickly. With a big release you have twenty features and you need investigate all of them."),
            ("Now a database change makes rollback impossible. What then?",
             "In this case I would not do the change in only one step. First I add the new column, without remove the old one. The application write in both. When we are sure, in another release, we delete the old column. So always is possible to go back to the previous version."),
            ("How do blue-green and canary releases compare?",
             "In blue-green you have two environments equals and you change all the traffic in one time. In canary you send only a small percentage of the users to the new version and you look the metrics. Canary is more safe, but it need good monitoring."),
            ("What is the difference between continuous delivery and continuous deployment?",
             "In delivery the version is ready for go to production, but a person decide when. In deployment it goes automatic, without nobody approving."),
            ("Great chat. Anything you want to know?", "How many people are in the team? That's enough for today, let's finish."),
        ],
        corrections=[
            C("C1", "I would like to practise about DevOps", "I would like to practise DevOps", "grammar", "preposition", "\"Practise\" takes the object directly.", "\"Practise\" não pede preposição."),
            C("C2", "software engineer. I am working with DevOps practices for about four years", "a software engineer. I have been working with DevOps practices for about four years", "grammar", "verb tense", "Use the present perfect continuous with \"for\".", "Use o present perfect continuous com \"for\"."),
            C("C2", "the person who take care of the pipelines", "the person who takes care of the pipelines", "grammar", "agreement", "\"Who\" refers to one person here.", "\"Who\" se refere a uma só pessoa aqui."),
            C("C2", "I enjoy to automate things", "I enjoy automating things", "grammar", "verb form", "\"Enjoy\" is followed by \"-ing\".", "Depois de \"enjoy\" vem o verbo em \"-ing\"."),
            C("C3", "Nobody noticed during two hours", "Nobody noticed for two hours", "grammar", "preposition", "\"For\" says how long.", "Para duração, use \"for\"."),
            C("C3", "a channel that nobody was looking", "a channel that nobody was watching", "vocabulary", "word choice", "You watch or monitor a channel.", "Para um canal, use \"watch\" ou \"monitor\"."),
            C("C3", "Since this day", "Since that day", "grammar", "other", "\"That\" points to a day in the past.", "\"That\" se refere a um dia no passado."),
            C("C3", "without to blame anyone", "without blaming anyone", "grammar", "verb form", "After a preposition use \"-ing\".", "Depois de preposição, use \"-ing\"."),
            C("C4", "how long takes, how many fails", "how long they take and how many fail", "grammar", "missing subject", "The question needs a subject, and \"many\" is plural.", "Falta o sujeito, e \"many\" pede plural."),
            C("C4", "the steps that today are manuals", "the steps that are manual today", "grammar", "plural or countable", "Adjectives have no plural in English.", "Adjetivos não têm plural em inglês."),
            C("C4", "small changes are more easy to test", "small changes are easier to test", "grammar", "comparative", "Say \"easier\".", "O comparativo de \"easy\" é \"easier\"."),
            C("C5", "if something break", "if something breaks", "grammar", "agreement", "\"Something\" is singular.", "\"Something\" é singular."),
            C("C5", "The rollback is also more simple", "The rollback is also simpler", "grammar", "comparative", "Say \"simpler\".", "O comparativo de \"simple\" é \"simpler\"."),
            C("C5", "the people is not tired", "people are not tired", "grammar", "agreement", "\"People\" is plural and needs no article here.", "\"People\" é plural e aqui não leva artigo."),
            C("C5", "you need investigate all of them", "you need to investigate all of them", "grammar", "verb form", "\"Need\" takes \"to\".", "\"Need\" pede \"to\"."),
            C("C6", "without remove the old one", "without removing the old one", "grammar", "verb form", "After \"without\" use \"-ing\".", "Depois de \"without\", use \"-ing\"."),
            C("C6", "The application write in both", "The application writes to both", "grammar", "agreement", "Add \"-s\", and you write \"to\" a column.", "Acrescente \"-s\"; escreve-se \"to\" uma coluna."),
            C("C6", "always is possible to go back", "it is always possible to go back", "grammar", "word order", "Subject first, then the verb, then \"always\".", "Primeiro o sujeito, depois o verbo e então \"always\"."),
            C("C7", "two environments equals", "two identical environments", "grammar", "word order", "The adjective comes before the noun and has no plural.", "O adjetivo vem antes do substantivo e não varia."),
            C("C7", "in one time", "all at once", "vocabulary", "literal translation", "The expression is \"all at once\".", "A expressão é \"all at once\"."),
            C("C7", "you look the metrics", "you watch the metrics", "grammar", "preposition", "\"Look\" needs \"at\"; \"watch\" is better here.", "\"Look\" precisa de \"at\"; aqui \"watch\" é melhor."),
            C("C8", "ready for go to production, but a person decide when", "ready to go to production, but a person decides when", "grammar", "verb form", "\"Ready to\" plus verb, and \"decides\".", "\"Ready to\" mais verbo, e \"decides\"."),
            C("C8", "without nobody approving", "without anybody approving", "grammar", "other", "English uses only one negative.", "O inglês não usa negação dupla."),
        ],
        questions=[
            Q("I2", "intro", T("Who are you?", "Quem é você?"), T("Software engineer, four years with DevOps, in charge of pipelines.", "Engenharia de software, quatro anos com DevOps, responsável pelos pipelines."), None, [], [], [],
              "I'm a software engineer, and I've been doing DevOps work for about four years. I look after our pipelines, and I love automating the boring parts."),
            Q("I3", "experience", T("A release that went wrong.", "Uma release que deu errado."), T("A memory leak unnoticed for two hours because alerts went to an ignored channel; blameless postmortem.", "Um vazamento de memória passou duas horas despercebido porque o alerta ia para um canal ignorado; postmortem sem culpados."), 7,
              [T("Honest, with cause and follow-up.", "Honesta, com causa e acompanhamento.")], [], [T("How the leak itself was found and prevented.", "Como o vazamento foi encontrado e evitado depois.")],
              "We shipped a memory leak, and nobody noticed for two hours because the alert went to a quiet channel. We ran a blameless postmortem, and now we review alerts every month."),
            Q("I4", "case", T("Fortnightly night releases, one in four fails. Six months: what do you do?", "Releases quinzenais à noite, uma em quatro falha. Seis meses: o que fazer?"), T("Measure, automate manual steps, ship smaller changes and move releases to daytime.", "Medir, automatizar as etapas manuais, entregar mudanças menores e passar as releases para o dia."), 7,
              [T("Starting with measurement and small batches is strong.", "Começar medindo e reduzindo o tamanho das entregas é um ótimo caminho.")], [],
              [T("Progressive delivery, automated rollback and a plan by month.", "Entrega progressiva, rollback automático e um plano mês a mês.")],
              "I'd measure frequency, lead time and failure rate first. Then I'd automate the manual steps and ship much smaller changes. By month four, I'd expect to release in daylight with a canary."),
            Q("I7", "concept", T("Compare blue-green and canary releases.", "Compare releases blue-green e canary."), T("Two identical environments switched at once, against a small share of users first with metrics.", "Dois ambientes idênticos trocados de uma vez, contra uma parcela pequena de usuários primeiro, olhando métricas."), 8,
              [T("Clear and with the real condition: monitoring.", "Clara e com a condição real: monitoramento.")], [], [T("The cost of running two environments.", "O custo de manter dois ambientes.")],
              "Blue-green switches all traffic between two identical environments. A canary sends a small share of users first and watches the metrics, so it's safer but needs good monitoring."),
            Q("I8", "concept", T("Continuous delivery versus continuous deployment.", "Entrega contínua versus implantação contínua."), T("Delivery keeps it ready with manual approval; deployment releases automatically.", "Na entrega fica pronto com aprovação manual; na implantação vai para produção automaticamente."), 8,
              [T("Exactly right.", "Exatamente isso.")], [], [],
              "With continuous delivery, every version is ready, but a person decides when to ship. With continuous deployment, it goes out on its own."),
        ],
        strengths=[T("You solved the database twist step by step: \"First I add the new column\".", "Você resolveu a virada do banco passo a passo: \"First I add the new column\"."),
                   T("You used the right professional term: \"postmortem\".", "Você usou o termo profissional certo: \"postmortem\".")],
        vocabulary=[V("to ship", "to release to users", "entregar para os usuários", "We ship small changes every day."),
                    V("blameless postmortem", "a review of an incident without blaming people", "análise de incidente sem culpados", "We ran a blameless postmortem the next day."),
                    V("to roll forward", "to fix with a new release instead of going back", "corrigir com uma nova versão", "We could not roll back, so we rolled forward."),
                    V("toil", "repetitive manual work", "trabalho manual repetitivo", "Automating deployments removes a lot of toil."),
                    V("lead time", "time from commit to production", "tempo do commit até a produção", "Our lead time fell from two weeks to one day.")],
        study=[S("Delivery metrics", "Métricas de entrega", "They turn your \"measure first\" into numbers.", "Elas transformam o seu \"medir primeiro\" em números."),
               S("Expand and contract migrations", "Migrações expand and contract", "You described it well; learn its name.", "Você descreveu bem; vale saber o nome.")],
        sounds=["deploy", "rollback", "three", "worked", "thirty"],
        range_quote="we did a postmortem", flow_quote="First I would measure", talk_quote="In this case", link_quote="After that",
    )


def rag():
    return dict(
        scenario="Support assistant with RAG", areas=["AI engineering"],
        title=T("AI engineering: a support assistant that must not invent", "Engenharia de IA: um assistente de suporte que não pode inventar"),
        summary=T("How you use AI tools at work, then a support assistant over twenty thousand articles, many of them outdated.",
                  "Como você usa ferramentas de IA no trabalho e, depois, um assistente de suporte sobre vinte mil artigos, muitos desatualizados."),
        tech=["RAG", "MCP", "Python"],
        turns=[
            ("Hello, lovely to have you here. Shall we talk about something with AI?", "Yes, sounds good. I have been studying this subject since some months."),
            ("Excellent. We're a telecom, and we want an assistant for customers. Tell me about yourself first.",
             "My name is {name}. I am developer since ten years, and in the last year I work on two projects with language models. One was a search inside the documentation of the company, the other was a assistant for the support team."),
            ("What did you learn from that support assistant?",
             "I learned that the quality of the documents matter more than the model. We had many documents duplicated and some were very old. The assistant was giving answers that was right two years ago. We created an owner for each document and a date of revision."),
            ("We have twenty thousand articles, and legal is worried about wrong answers. How would you design it?",
             "I would start with retrieval augmented generation. I would split the articles in small parts, keeping the title and the date in each part. When a customer ask, we search the most relevant parts and send to the model with a instruction to answer only using them. If it don't find nothing, the assistant must say that it don't know and transfer to a human."),
            ("How do you know it is good enough to launch?",
             "We need a set of real questions with the expected answers, made with the support team. Each change we run this set and compare. For the price questions I would be more strict, maybe the answer come directly of the price system, not of the model. Also I would show the source for the customer."),
            ("The assistant has just promised a discount that does not exist. What now?",
             "First I would turn off the answers about discount, this is a risk. Then I would look the logs to understand if the problem was the retrieval or the model. Probably there is a old campaign article. We would remove it and add this case in the tests, for it not happen again."),
            ("When is retrieval better than fine-tuning?",
             "When the information changes a lot, retrieval is better because you only update the documents. Fine-tuning is good for teach a style or a format, but it is expensive for keep updated."),
            ("How do you evaluate a system whose answers are never the same?",
             "I don't compare the exact text. I check if the important facts are there and if it didn't invented anything. We can use another model as judge, but a person should review a sample, because the judge also make mistakes."),
            ("That's lovely. Any question for me?", "Which languages your customers speak? Thank you, I would like to end the interview now."),
        ],
        corrections=[
            C("C1", "I have been studying this subject since some months", "I have been studying this subject for a few months", "grammar", "preposition", "\"For\" goes with a period, \"since\" with a starting point.", "\"For\" indica duração; \"since\" indica o ponto de partida."),
            C("C2", "I am developer since ten years", "I have been a developer for ten years", "grammar", "verb tense", "Use the present perfect, and \"a developer\".", "Use o present perfect e diga \"a developer\"."),
            C("C2", "in the last year I work on two projects", "last year I worked on two projects", "grammar", "verb tense", "A finished period asks for the past.", "Um período encerrado pede o passado."),
            C("C2", "the other was a assistant", "the other was an assistant", "grammar", "article", "\"An\" before a vowel sound.", "Use \"an\" antes de som de vogal."),
            C("C3", "the quality of the documents matter more", "the quality of the documents matters more", "grammar", "agreement", "The subject is \"quality\".", "O sujeito é \"quality\"."),
            C("C3", "many documents duplicated", "many duplicated documents", "grammar", "word order", "The adjective comes before the noun.", "O adjetivo vem antes do substantivo."),
            C("C3", "answers that was right", "answers that were right", "grammar", "agreement", "\"Answers\" is plural.", "\"Answers\" está no plural."),
            C("C3", "a date of revision", "a review date", "vocabulary", "literal translation", "The natural term is \"review date\".", "O termo natural é \"review date\"."),
            C("C4", "split the articles in small parts", "split the articles into small chunks", "vocabulary", "word choice", "You split \"into\", and the term is \"chunks\".", "Divide-se \"into\", e o termo é \"chunks\"."),
            C("C4", "When a customer ask", "When a customer asks", "grammar", "agreement", "Singular subject: add \"-s\".", "Sujeito no singular: acrescente \"-s\"."),
            C("C4", "with a instruction", "with an instruction", "grammar", "article", "\"An\" before a vowel sound.", "Use \"an\" antes de som de vogal."),
            C("C4", "If it don't find nothing", "If it doesn't find anything", "grammar", "other", "One negative only, and \"doesn't\".", "Só uma negação, e \"doesn't\"."),
            C("C4", "say that it don't know", "say that it doesn't know", "grammar", "agreement", "\"It\" takes \"doesn't\".", "\"It\" pede \"doesn't\"."),
            C("C5", "Each change we run this set", "After each change we run this set", "grammar", "sentence structure", "A preposition is needed to link the time.", "Falta a preposição que liga o momento."),
            C("C5", "the answer come directly of the price system", "the answer should come directly from the pricing system", "grammar", "preposition", "Something comes \"from\" a place.", "Algo vem \"from\" um lugar."),
            C("C6", "I would look the logs", "I would look at the logs", "grammar", "preposition", "\"Look at\" needs \"at\".", "\"Look at\" precisa do \"at\"."),
            C("C6", "there is a old campaign article", "there is an old campaign article", "grammar", "article", "\"An\" before a vowel sound.", "Use \"an\" antes de som de vogal."),
            C("C6", "for it not happen again", "so that it does not happen again", "grammar", "connector", "Use \"so that\" plus a full clause.", "Use \"so that\" seguido de uma oração completa."),
            C("C7", "good for teach a style", "good for teaching a style", "grammar", "verb form", "After \"for\" use \"-ing\".", "Depois de \"for\", use \"-ing\"."),
            C("C7", "expensive for keep updated", "expensive to keep up to date", "grammar", "verb form", "\"Expensive to\" plus the base verb.", "\"Expensive to\" mais o verbo na forma base."),
            C("C8", "if it didn't invented anything", "whether it invented anything", "grammar", "verb form", "After \"did\" the verb has no past ending.", "Depois de \"did\", o verbo não vai para o passado."),
            C("C8", "the judge also make mistakes", "the judge also makes mistakes", "grammar", "agreement", "Singular subject: \"makes\".", "Sujeito no singular: \"makes\"."),
            C("C9", "Which languages your customers speak?", "Which languages do your customers speak?", "grammar", "question form", "Questions need the auxiliary \"do\".", "Perguntas precisam do auxiliar \"do\"."),
        ],
        questions=[
            Q("I2", "intro", T("Tell me about yourself.", "Fale sobre você."), T("Ten years of development, recently two projects with language models.", "Dez anos de desenvolvimento, com dois projetos recentes com modelos de linguagem."), None, [], [], [],
              "I've been a developer for ten years. Last year I built two things with language models: a documentation search and a support assistant."),
            Q("I3", "experience", T("What you learned from the support assistant.", "O que você aprendeu com o assistente de suporte."), T("Document quality matters most; owners and review dates fixed outdated answers.", "A qualidade dos documentos é o que mais pesa; donos e datas de revisão resolveram as respostas desatualizadas."), 8,
              [T("A real lesson with a concrete fix.", "Uma lição real, com correção concreta.")], [], [T("How you measured the improvement.", "Como você mediu a melhora.")],
              "The documents mattered more than the model. Some were duplicated or two years old, so we gave each one an owner and a review date."),
            Q("I4", "case", T("Design an assistant over twenty thousand articles.", "Desenhe um assistente sobre vinte mil artigos."), T("Retrieval with chunks that keep title and date, answers only from sources, and handover to a human.", "Recuperação com trechos que mantêm título e data, respostas só com base nas fontes e transferência para um humano."), 7,
              [T("Refusal and human handover are exactly what legal needs.", "Recusar e transferir para um humano é o que o jurídico precisa.")], [],
              [T("Filtering outdated articles and the three second latency limit.", "Filtrar artigos vencidos e o limite de três segundos de resposta.")],
              "I'd use retrieval, with chunks that keep their title and date, and filter out expired content. The model answers only from those chunks and cites them. If nothing fits, it says so and hands over to a person."),
            Q("I7", "concept", T("Retrieval or fine-tuning?", "Recuperação ou fine-tuning?"), T("Retrieval for changing facts, fine-tuning for style and format.", "Recuperação para fatos que mudam e fine-tuning para estilo e formato."), 7,
              [T("The right dividing line.", "A linha divisória certa.")], [], [T("That they can be combined.", "Que os dois podem ser combinados.")],
              "If facts change often, I use retrieval, because I only update documents. Fine-tuning is better for tone or format."),
            Q("I8", "concept", T("Evaluating answers that are never the same.", "Avaliar respostas que nunca são iguais."), T("Check facts and invention, use a model as judge and review samples.", "Checar fatos e invenções, usar um modelo como juiz e revisar amostras."), 8,
              [T("Practical and aware of the judge's limits.", "Prática e ciente dos limites do juiz.")], [], [T("A pass threshold before release.", "Um critério mínimo de aprovação antes de publicar.")],
              "I don't compare exact text. I check the key facts and that nothing was made up. A model can grade at scale, and people review a sample."),
        ],
        strengths=[T("You gave a clear lesson first and the details after: \"I learned that the quality of the documents\".", "Você deu a lição primeiro e os detalhes depois: \"I learned that the quality of the documents\"."),
                   T("You thought about safety on your own: \"transfer to a human\".", "Você pensou em segurança por conta própria: \"transfer to a human\".")],
        vocabulary=[V("chunk", "a small piece of a document", "trecho de um documento", "Each chunk keeps the title of the article."),
                    V("to hand over", "to pass the conversation to a person", "transferir para uma pessoa", "The assistant hands over when it is not sure."),
                    V("to make up", "to invent something false", "inventar", "The model made up a discount."),
                    V("outdated", "no longer current", "desatualizado", "We removed the outdated articles."),
                    V("ground truth", "the answers known to be correct", "respostas de referência", "The support team wrote the ground truth.")],
        study=[S("Retrieval evaluation", "Avaliação da recuperação", "You measured answers but not whether the right article was found.", "Você mediu as respostas, mas não se o artigo certo foi encontrado."),
               S("Prompt injection", "Prompt injection", "Customer text reaches the model in your design.", "No seu design, texto do cliente chega ao modelo.")],
        sounds=["answer", "latency", "three", "thirty", "schema"],
        range_quote="I would start with retrieval augmented generation", flow_quote="I don't compare the exact text", talk_quote="Yes, sounds good", link_quote="Then I would",
    )


def slow_page():
    return dict(
        scenario="Slow first screen", areas=["Frontend development", "Scalability and performance"],
        title=T("Frontend: a product page that takes seven seconds", "Frontend: uma página de produto que leva sete segundos"),
        summary=T("A screen you are proud of, then a marketplace losing sales on cheap phones.",
                  "Uma tela da qual você se orgulha e, depois, um marketplace perdendo vendas em celulares simples."),
        tech=["React", "TypeScript"],
        turns=[
            ("Hi! What would you like today?", "Maybe something of frontend. I work more in backend, but I need to train this too."),
            ("No problem. We're an online marketplace for handmade things. Who am I talking to?",
             "I'm {name}. I'm a developer in a company of logistics. My team do web applications for the drivers and for the office. I'm the one who more knows about performance."),
            ("Tell me about a screen you are proud of.",
             "We had a screen with a list very big of deliveries. It was taking eight seconds for open. I discovered that we were bringing all the columns and rendering all the lines. I did a pagination and virtualisation, and now it open in less than one second. The users were very happy with it."),
            ("Our product page takes seven seconds on a cheap phone, and sales dropped. Where do you start?",
             "I would first measure in real users, not only in my computer. Then I would look the size of the bundle and the number of requests. Probably the trackers scripts and the two libraries of components are the main responsibles. I would load them later, after the content appear."),
            ("Would you render on the server?",
             "For the product page, yes, I think it worth. The user see the image and the price more fast. But the server has more work, so I would put a cache for the pages that don't change much."),
            ("Your changes look fast in tests, but real users see almost no difference. Why?",
             "Maybe my test is with a fast network and a good phone. The real users have a slow connection and old devices. I would separate the data by type of device and by country. It is possible also that the images are the problem, and in the test they was already in the cache."),
            ("What happens between typing an address and seeing the page?",
             "The browser search the IP address, opens a connection and ask the page. The server answers with the HTML, and then the browser download the styles and scripts. After, it build the structure and paint the screen."),
            ("And what makes a component easy to reuse?",
             "It should do only one thing and receive what it need by parameters. If it depend of the global state, is difficult to use in other place."),
            ("Nice. Anything for me?", "Do you have a designer in the team? I think is enough for today, thanks."),
        ],
        corrections=[
            C("C1", "something of frontend", "something about frontend", "grammar", "preposition", "You talk \"about\" a subject.", "Sobre um assunto, use \"about\"."),
            C("C2", "a company of logistics", "a logistics company", "natural", "literal translation", "The describing noun comes first.", "O substantivo que qualifica vem antes."),
            C("C2", "My team do web applications", "My team builds web applications", "vocabulary", "collocation", "Applications are built, not done.", "Aplicações são \"built\", não \"done\"."),
            C("C2", "the one who more knows about performance", "the one who knows the most about performance", "grammar", "comparative", "Superlative goes with \"the most\" after the verb.", "O superlativo usa \"the most\" depois do verbo."),
            C("C3", "a list very big of deliveries", "a very big list of deliveries", "grammar", "word order", "The adjective comes before the noun.", "O adjetivo vem antes do substantivo."),
            C("C3", "taking eight seconds for open", "taking eight seconds to open", "grammar", "verb form", "Use \"to\" plus verb.", "Use \"to\" mais o verbo."),
            C("C3", "rendering all the lines", "rendering all the rows", "vocabulary", "false friend", "A table has \"rows\".", "Em tabelas, linha é \"row\"."),
            C("C3", "now it open in less than one second", "now it opens in under a second", "grammar", "agreement", "\"It\" takes \"opens\".", "\"It\" pede \"opens\"."),
            C("C4", "measure in real users", "measure with real users", "grammar", "preposition", "You measure \"with\" users.", "Mede-se \"with\" usuários."),
            C("C4", "not only in my computer", "not only on my computer", "grammar", "preposition", "Things happen \"on\" a computer.", "Em computador, use \"on\"."),
            C("C4", "I would look the size of the bundle", "I would look at the size of the bundle", "grammar", "preposition", "\"Look at\".", "\"Look at\" precisa do \"at\"."),
            C("C4", "the trackers scripts", "the tracking scripts", "grammar", "plural or countable", "A noun used as an adjective has no plural.", "Substantivo usado como adjetivo não vai para o plural."),
            C("C4", "the main responsibles", "the main culprits", "vocabulary", "word choice", "\"Responsible\" is not a noun in English.", "\"Responsible\" não é substantivo em inglês."),
            C("C4", "after the content appear", "after the content appears", "grammar", "agreement", "\"Content\" is singular.", "\"Content\" é singular."),
            C("C5", "I think it worth", "I think it is worth it", "grammar", "sentence structure", "\"It is worth it\" needs the verb \"be\".", "A expressão é \"it is worth it\", com o verbo \"be\"."),
            C("C5", "The user see the image and the price more fast", "The user sees the image and the price faster", "grammar", "comparative", "\"Faster\", and \"sees\".", "\"Faster\" e \"sees\"."),
            C("C6", "in the test they was already in the cache", "in the test they were already cached", "grammar", "agreement", "\"They\" takes \"were\".", "\"They\" pede \"were\"."),
            C("C7", "The browser search the IP address", "The browser looks up the IP address", "vocabulary", "word choice", "You \"look up\" an address.", "Para um endereço, use \"look up\"."),
            C("C7", "and ask the page", "and asks for the page", "grammar", "preposition", "You ask \"for\" a thing.", "Pede-se \"for\" alguma coisa."),
            C("C7", "After, it build the structure", "After that, it builds the structure", "grammar", "connector", "\"After\" needs an object: \"after that\".", "\"After\" precisa de complemento: \"after that\"."),
            C("C8", "receive what it need", "receive what it needs", "grammar", "agreement", "\"It needs\".", "\"It\" pede \"needs\"."),
            C("C8", "If it depend of the global state, is difficult to use in other place", "If it depends on global state, it is difficult to use somewhere else", "grammar", "preposition", "\"Depend on\", and keep the subject \"it\".", "\"Depend on\", sem omitir o \"it\"."),
            C("C9", "I think is enough for today", "I think that is enough for today", "grammar", "missing subject", "Keep the subject.", "Não omita o sujeito."),
        ],
        questions=[
            Q("I2", "intro", T("Who are you?", "Quem é você?"), T("Developer at a logistics company, the performance reference in the team.", "Desenvolvimento em uma empresa de logística, referência em performance no time."), None, [], [], [],
              "I'm a developer at a logistics company. My team builds web apps for drivers and office staff, and I'm usually the one who handles performance."),
            Q("I3", "experience", T("A screen you are proud of.", "Uma tela da qual você se orgulha."), T("A delivery list from eight seconds to under one with pagination and virtualisation.", "Uma lista de entregas passou de oito segundos para menos de um com paginação e virtualização."), 8,
              [T("Numbers before and after, and a clear cause.", "Números de antes e depois e causa clara.")], [], [],
              "Our delivery list took eight seconds to open. We were loading every column and rendering every row. With pagination and virtualisation, it now opens in under a second."),
            Q("I4", "case", T("A seven second product page on cheap phones: where do you start?", "Página de produto com sete segundos em celulares simples: por onde começar?"), T("Measure real users, check bundle and requests, defer trackers and libraries.", "Medir usuários reais, ver bundle e requisições e adiar rastreadores e bibliotecas."), 7,
              [T("Real user measurement first.", "Medir usuários reais em primeiro lugar.")], [],
              [T("Images and fonts, usually the largest cost.", "Imagens e fontes, em geral o maior custo.")],
              "I'd start with data from real users on real phones. Then I'd check the bundle, the images and the third party scripts, and load anything that isn't needed for the first screen afterwards."),
            Q("I7", "concept", T("From typing an address to seeing the page.", "De digitar um endereço até ver a página."), T("Name lookup, connection, request, HTML, assets, build and paint.", "Resolução de nome, conexão, requisição, HTML, arquivos, montagem e pintura."), 6,
              [T("The main steps in order.", "As etapas principais em ordem.")], [], [T("The secure handshake and caching along the way.", "O handshake seguro e os caches no caminho.")],
              "The browser looks up the address, opens a secure connection and requests the page. It reads the HTML, fetches styles and scripts, builds the page and paints it."),
            Q("I8", "concept", T("What makes a component reusable?", "O que torna um componente reutilizável?"), T("One responsibility, inputs by parameters, no global state.", "Uma responsabilidade, entradas por parâmetros e sem estado global."), 7,
              [T("Concrete and correct.", "Concreta e correta.")], [], [T("Accessibility and a small, stable interface.", "Acessibilidade e uma interface pequena e estável.")],
              "It does one job, gets what it needs through its inputs and doesn't reach into global state. Then I can drop it anywhere."),
        ],
        strengths=[T("You gave numbers without being asked: \"eight seconds\" and \"less than one second\".", "Você deu números sem ninguém pedir: \"eight seconds\" e \"less than one second\"."),
                   T("You were honest about your limits: \"I work more in backend\".", "Você foi sincero sobre seus limites: \"I work more in backend\".")],
        vocabulary=[V("to defer", "to load or do later", "adiar", "We defer the tracking scripts."),
                    V("culprit", "the cause of a problem", "o culpado pelo problema", "Large images were the main culprit."),
                    V("low-end device", "a cheap, slow phone or computer", "aparelho de entrada", "We test on a low-end device."),
                    V("to drop", "to fall", "cair", "Sales dropped on mobile."),
                    V("third party script", "code from another company running in your page", "script de terceiros", "Each third party script costs time.")],
        study=[S("Web performance metrics", "Métricas de performance web", "You spoke about measuring but named no metric.", "Você falou em medir, mas não citou nenhuma métrica."),
               S("Image delivery", "Entrega de imagens", "It is often the biggest gain on a product page.", "Costuma ser o maior ganho em uma página de produto.")],
        sounds=["bundle", "browser", "cache", "thirty", "height"],
        range_quote="not only in my computer" if False else "we were bringing all the columns", flow_quote="I would first measure", talk_quote="For the product page, yes", link_quote="so I would",
    )


def cloud_bill():
    return dict(
        scenario="Cloud bill out of control", areas=["Cloud computing", "Solutions architecture"],
        title=T("Cloud computing: cutting a bill that tripled", "Computação em nuvem: cortar uma conta que triplicou"),
        summary=T("A migration you took part in, then a forty percent cost cut without hurting customers.",
                  "Uma migração da qual você participou e, depois, um corte de quarenta por cento nos custos sem prejudicar clientes."),
        tech=["AWS", "Terraform"],
        turns=[
            ("Good morning. Cloud today, or something else?", "Cloud is good. I am preparing myself for a interview next month."),
            ("Then let's make it count. We book hotels, and finance is unhappy. Introduce yourself.",
             "I am {name} and I work like a solutions developer. I have been participated in a migration to cloud, and since then I am interested in costs, because our bill increased very much."),
            ("What happened in that migration?",
             "We moved the servers like they were, it was a lift and shift. It was fast, but after we paid for machines that stayed idle all the night. Nobody was responsible for the costs. I proposed to tag each resource with the team, and with this we could see who was spending."),
            ("Our bill tripled and the CFO wants forty percent less in six months. What is your plan?",
             "In the first month I would give visibility, with tags and a report for each team. Then I would attack the easy things: turn off what nobody use, reduce the machines that are too big and stop the test environments in the weekend. Only after that I would think in buy reserved capacity."),
            ("Why not buy the commitment on day one? It's an instant discount.",
             "Because if we reserve the capacity before to clean, we pay a discount for something that we don't need. It is better to reduce first and after to commit for the base that stays."),
            ("Half of the savings depend on a team that refuses to change anything. Now what?",
             "I would try to understand why they refuse. Maybe they are afraid to break something in the production. I would offer to help them and do a test in a small part. And I would show to their manager how much money is being wasted, but without to make it a fight."),
            ("When is serverless a bad idea?",
             "When the load is constant and high, because it becomes more expensive than containers. Also when you need very low latency always, the cold start can be a problem. And long processes does not fit well."),
            ("How do you think about vendor lock-in?",
             "I think some lock-in is normal. The question is how much cost to leave and how much we gain by using the service. I would avoid it only in the parts that is critical for the business to move."),
            ("Very good. Questions?", "What is the more expensive service you use today? Let's stop here, thank you so much."),
        ],
        corrections=[
            C("C1", "for a interview", "for an interview", "grammar", "article", "\"An\" before a vowel sound.", "Use \"an\" antes de som de vogal."),
            C("C2", "I work like a solutions developer", "I work as a solutions developer", "vocabulary", "word choice", "\"As\" for a job; \"like\" means similar to.", "Para cargo, use \"as\"; \"like\" significa \"parecido com\"."),
            C("C2", "I have been participated in a migration to cloud", "I took part in a migration to the cloud", "grammar", "verb tense", "A finished project takes the past simple.", "Um projeto encerrado pede o past simple."),
            C("C2", "our bill increased very much", "our bill went up a lot", "natural", "collocation", "\"Went up a lot\" sounds natural.", "\"Went up a lot\" soa mais natural."),
            C("C3", "like they were", "as they were", "grammar", "connector", "Use \"as\" before a clause here.", "Antes de uma oração, use \"as\"."),
            C("C3", "stayed idle all the night", "sat idle all night", "grammar", "article", "No article in \"all night\".", "Em \"all night\" não vai artigo."),
            C("C3", "I proposed to tag each resource with the team", "I proposed tagging each resource with its team", "grammar", "verb form", "\"Propose\" is usually followed by \"-ing\".", "Depois de \"propose\", o usual é \"-ing\"."),
            C("C4", "turn off what nobody use", "turn off what nobody uses", "grammar", "agreement", "\"Nobody\" is singular.", "\"Nobody\" é singular."),
            C("C4", "in the weekend", "at the weekend", "grammar", "preposition", "Say \"at\" or \"on the weekend\".", "O certo é \"at\" ou \"on the weekend\"."),
            C("C4", "think in buy reserved capacity", "think about buying reserved capacity", "grammar", "preposition", "\"Think about\" plus \"-ing\".", "\"Think about\" mais \"-ing\"."),
            C("C5", "before to clean", "before cleaning up", "grammar", "verb form", "After \"before\" use \"-ing\".", "Depois de \"before\", use \"-ing\"."),
            C("C5", "after to commit for the base that stays", "then commit to the baseline that remains", "grammar", "preposition", "You commit \"to\" something.", "Assume-se compromisso \"to\" algo."),
            C("C6", "afraid to break something in the production", "afraid of breaking something in production", "grammar", "preposition", "\"Afraid of\" plus \"-ing\", with no article.", "\"Afraid of\" mais \"-ing\", sem artigo."),
            C("C6", "I would show to their manager", "I would show their manager", "grammar", "preposition", "No \"to\" after \"show\" here.", "Aqui \"show\" não leva \"to\"."),
            C("C6", "without to make it a fight", "without making it a fight", "grammar", "verb form", "After \"without\" use \"-ing\".", "Depois de \"without\", use \"-ing\"."),
            C("C7", "long processes does not fit well", "long processes do not fit well", "grammar", "agreement", "Plural subject: \"do\".", "Sujeito no plural: \"do\"."),
            C("C8", "how much cost to leave", "how much it costs to leave", "grammar", "missing subject", "Add the subject \"it\".", "Falta o sujeito \"it\"."),
            C("C8", "the parts that is critical", "the parts that are critical", "grammar", "agreement", "\"Parts\" is plural.", "\"Parts\" está no plural."),
            C("C9", "What is the more expensive service", "What is the most expensive service", "grammar", "comparative", "Use the superlative with \"the most\".", "Use o superlativo \"the most\"."),
        ],
        questions=[
            Q("I2", "intro", T("Introduce yourself.", "Apresente-se."), T("Solutions developer who took part in a cloud migration and cares about cost.", "Desenvolvimento de soluções, com participação em uma migração para a nuvem e foco em custo."), None, [], [], [],
              "I work as a solutions developer. I took part in a move to the cloud, and since then I've paid close attention to cost."),
            Q("I3", "experience", T("What happened in your migration.", "O que aconteceu na sua migração."), T("Lift and shift left idle machines; tagging by team made spending visible.", "O lift and shift deixou máquinas ociosas; marcar recursos por time deu visibilidade ao gasto."), 7,
              [T("Visibility and ownership, the right first step.", "Visibilidade e responsabilidade, o primeiro passo certo.")], [], [T("How much was saved.", "Quanto foi economizado.")],
              "We did a lift and shift, so machines sat idle all night and nobody owned the bill. I suggested tagging every resource by team, and then we could see who was spending."),
            Q("I4", "case", T("Forty percent less in six months: your plan.", "Quarenta por cento a menos em seis meses: seu plano."), T("Visibility first, then unused resources, right-sizing and schedules, then commitments.", "Primeiro visibilidade, depois recursos sem uso, redimensionamento e horários e só então compromissos."), 8,
              [T("A very sensible order of work.", "Uma ordem de trabalho muito sensata.")], [], [T("A target per step and checking that customers are not affected.", "Uma meta por etapa e a verificação de que os clientes não são afetados.")],
              "Month one is visibility. Then I remove what nobody uses, shrink what's oversized and switch off test environments at weekends. Only then would I commit to the capacity that's left."),
            Q("I7", "concept", T("When is serverless a bad idea?", "Quando serverless é uma má ideia?"), T("Constant high load, strict latency and long processes.", "Carga alta e constante, latência rígida e processos longos."), 8,
              [T("Three correct cases.", "Três casos corretos.")], [], [],
              "With a steady, heavy load it often costs more than containers. Cold starts hurt when latency is strict, and long jobs don't fit."),
            Q("I8", "concept", T("How do you think about lock-in?", "Como você pensa sobre lock-in?"), T("Some is normal; weigh exit cost against gain.", "Algum é normal; pese o custo de sair contra o ganho."), 6,
              [T("Balanced view.", "Visão equilibrada.")], [], [T("A concrete example.", "Um exemplo concreto.")],
              "Some lock-in is fine. I compare what it would cost to leave with what the service gives us today, and I only stay portable where it really matters."),
        ],
        strengths=[T("You gave a plan with time: \"In the first month I would give visibility\".", "Você apresentou um plano com prazos: \"In the first month I would give visibility\"."),
                   T("You handled the difficult team with empathy: \"I would try to understand why they refuse\".", "Você lidou com o time resistente com empatia: \"I would try to understand why they refuse\".")],
        vocabulary=[V("right-sizing", "choosing the correct size of a resource", "ajustar o tamanho dos recursos", "Right-sizing saved us ten percent."),
                    V("idle", "switched on but doing nothing", "ocioso", "The machines sat idle all night."),
                    V("commitment", "a promise to use an amount for a discount", "compromisso de uso", "We signed a one year commitment."),
                    V("to push back", "to resist a proposal", "resistir a uma proposta", "The team pushed back on the change."),
                    V("quick win", "an easy improvement with fast results", "ganho rápido", "Turning off unused disks was a quick win.")],
        study=[S("Unit economics", "Custo por unidade de negócio", "Cost per booking shows whether the cut is real.", "O custo por reserva mostra se o corte é real."),
               S("Commitment discounts", "Descontos por compromisso", "You know the order; learn how to size them.", "Você sabe a ordem; aprenda a dimensioná-los.")],
        sounds=["budget", "latency", "three", "thirty", "worked", "height"],
        range_quote="attack the easy things", flow_quote="I think some lock-in is normal", talk_quote="I would try to understand why they refuse", link_quote="Only after that",
    )


TEXTS = [flash_sale, deadlocks, pipeline, rag, slow_page, cloud_bill]


# ---------------------------------------------------------------- variation

PRACTICE = {
    "agreement": (T("The third person \"-s\"", "O \"-s\" da terceira pessoa"), T("Describe how one service works for five minutes, starting every sentence with \"It\". Stress the final \"s\".", "Descreva por cinco minutos como um serviço funciona, começando cada frase com \"It\". Reforce o \"s\" final.")),
    "verb form": (T("Verbs after \"to\" and prepositions", "Verbos depois de \"to\" e de preposições"), T("Say ten sentences with \"without\", \"before\" and \"for\" followed by \"-ing\", about your last release.", "Diga dez frases com \"without\", \"before\" e \"for\" seguidas de \"-ing\", sobre sua última release.")),
    "verb tense": (T("Past simple and present perfect", "Past simple e present perfect"), T("Tell your last project twice: finished facts in the past, then what is still true with \"have been\" and \"for\".", "Conte seu último projeto duas vezes: os fatos encerrados no passado e o que continua valendo com \"have been\" e \"for\".")),
    "preposition": (T("Verbs and their prepositions", "Verbos e suas preposições"), T("Practise \"look at\", \"depend on\", \"explain to\" and \"ask for\" in your own sentences.", "Treine \"look at\", \"depend on\", \"explain to\" e \"ask for\" em frases suas.")),
    "article": (T("\"A\" and \"an\"", "\"A\" e \"an\""), T("Name ten things in your system with the article: a queue, an index, an alert.", "Cite dez coisas do seu sistema com o artigo: a queue, an index, an alert.")),
    "comparative": (T("Comparatives", "Comparativos"), T("Compare two solutions aloud with \"faster\", \"simpler\" and \"safer\".", "Compare duas soluções em voz alta usando \"faster\", \"simpler\" e \"safer\".")),
    "missing subject": (T("Never drop the subject", "Nunca omita o sujeito"), T("Answer five questions starting with \"It depends\" or \"It is\".", "Responda cinco perguntas começando com \"It depends\" ou \"It is\".")),
}
PRACTICE_OTHER = (T("Say the corrections aloud", "Repita as correções em voz alta"), T("Read each corrected sentence three times, then use it again with your own example.", "Leia cada frase corrigida três vezes e depois use-a em um exemplo seu."))

RATIONALE = {
    "B1": (T("You keep going and can be understood, but basic mistakes appear often in new situations.", "Você se mantém falando e é possível entender, mas erros básicos aparecem com frequência em situações novas."),
           T("To reach the next level, control the present tense endings and give longer answers without restarting.", "Para chegar ao próximo nível, controle as terminações do presente e dê respostas mais longas sem recomeçar.")),
    "B1+": (T("Solid in familiar topics, with clear ideas; control drops when you defend a decision.", "Base firme em assuntos conhecidos, com ideias claras; o controle cai quando você defende uma decisão."),
            T("B2 asks for steadier grammar under pressure and more linking between your points.", "O B2 pede gramática mais estável sob pressão e mais ligação entre as ideias.")),
    "B2": (T("Clear, linked answers and good control; the mistakes rarely get in the way.", "Respostas claras e encadeadas, com bom controle; os erros raramente atrapalham."),
           T("C1 asks for more precise vocabulary and complex sentences that come without planning.", "O C1 pede vocabulário mais preciso e frases complexas que saiam sem planejamento.")),
}
ORDER = ["B1", "B1+", "B2", "B2+"]


def shift(t, rng, bias):
    """Level of one aspect: B1 at the start of the history, B2 at the end."""
    v = 2 * t + bias + rng.uniform(-.3, .3)
    return ORDER[max(0, min(3, round(v)))]


def schedule(count, rng):
    """Days ago of each interview, oldest first: a streak of 4 now, one of 7 earlier, the rest apart."""
    days = list(range(min(4, count)))
    days += list(range(24, 24 + min(7, count - len(days))))
    # one or two empty days between the others, growing with age
    free, day = [], 6
    while len(free) < count - len(days):
        if not 22 <= day <= 32:
            free.append(day)
            day += rng.choice([3, 4] if day < 45 else [10, 13, 15, 18])
        else:
            day += 1
    return sorted(days + free, reverse=True)


def talk(said, start, step, name):
    """The transcript, with a time for each turn."""
    turns, at = [], start
    for k, pair in enumerate(said, 1):
        for role, line in zip("IC", pair):
            line = line.replace("{name}", name or "Ana")
            first = at
            at = at + timedelta(seconds=round(step * (.4 if role == "I" else 1.4)))
            stamp = lambda d: d.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
            turns.append({"id": f"{role}{k}", "text": line, "from": stamp(first), "at": stamp(at),
                          "lines": 1 + len(line) // 140, "voice": True})
    return turns


def build(n, count, days_ago, order, name, now, rng, base):
    text = base[order[n % len(order)]]
    t = n / max(count - 1, 1)
    start = (now - timedelta(days=days_ago)).replace(hour=rng.choice([7, 8, 12, 18, 19, 21]), minute=rng.randrange(60),
                                                     second=rng.randrange(60), microsecond=0)
    if days_ago == 0 and start > now - timedelta(minutes=30):
        start = max(now - timedelta(minutes=30), now.replace(hour=0, minute=0, second=1, microsecond=0))

    # fewer mistakes over time; the ones not chosen are already fixed in the transcript
    want = max(6, min(15, round(15 - 8 * t + rng.randint(-1, 1))))
    chosen = sorted(rng.sample(range(len(text["corrections"])), want))
    corrections = [dict(text["corrections"][i]) for i in chosen]
    said = [[i, c] for i, c in text["turns"]]
    for i, c in enumerate(text["corrections"]):
        if i not in chosen:
            k = int(c["turn"][1:]) - 1
            said[k][1] = said[k][1].replace(c["said"], c["correct"])
    turns = talk(said, start, rng.uniform(55, 85), name)

    levels = {k: shift(t, rng, b) for k, b in (("range", .1), ("accuracy", -.25), ("fluency", .3), ("interaction", .3), ("coherence", 0))}
    main = sorted(("B1", "B1+", "B2"), key=lambda x: abs(ORDER.index(x) - sum(ORDER.index(v) for v in levels.values()) / 5))[0]
    ex = corrections[0]["said"]
    aspects = {
        "range": T(f'Enough words for the topic, as in "{text["range_quote"]}".', f'Vocabulário suficiente para o tema, como em "{text["range_quote"]}".'),
        "accuracy": T(f'Basic structures still slip, for example "{ex}".', f'Estruturas básicas ainda escapam, por exemplo "{ex}".'),
        "fluency": T(f'You keep talking and start answers well: "{text["flow_quote"]}".', f'Você mantém a fala e começa bem as respostas: "{text["flow_quote"]}".'),
        "interaction": T(f'You react to the interviewer naturally: "{text["talk_quote"]}".', f'Você reage ao entrevistador com naturalidade: "{text["talk_quote"]}".'),
        "coherence": T(f'Ideas follow an order, with links such as "{text["link_quote"]}".', f'As ideias seguem uma ordem, com conectores como "{text["link_quote"]}".'),
    }
    patterns = [p for p, _ in Counter(c["pattern"] for c in corrections).most_common() if p in PRACTICE][:3]
    practice = [{"title": a, "how": b} for a, b in ([PRACTICE[p] for p in patterns] or [PRACTICE_OTHER])]

    delta = round(2.2 * t - 1.4 + rng.uniform(-.7, .7))
    clamp = lambda v: max(0, min(10, v + delta))
    questions = [dict(q, score=None if q["score"] is None else clamp(q["score"] + rng.choice([-1, 0, 0, 1]))) for q in text["questions"]]
    if n % 5 == 3:
        questions = questions[1:]  # some interviews skip the introduction: 4 questions
    base_dim = {"requirements": 5, "design": 7, "tradeoffs": 6, "depth": 6, "scale_reliability": 6, "operations": 6, "structure": 7}
    dims = {k: clamp(v + rng.choice([-1, 0, 0, 1])) for k, v in base_dim.items()}
    if rng.random() < .4:
        dims[rng.choice(["operations", "scale_reliability", "requirements"])] = None

    d = {
        "id": "eti-" + start.strftime("%Y%m%d-%H%M%S"), "started_at": start.isoformat(timespec="seconds"),
        "scenario": text["scenario"], "drawn": [],
        "title": text["title"], "summary": text["summary"], "areas": text["areas"],
        "mode": "directed" if rng.random() < .3 else "random",
        "focus": {"topics": text["areas"], "technologies": text["tech"]},
        "english": {
            "aspects": {k: {"level": levels[k], "comment": aspects[k]} for k in levels},
            "level_rationale": RATIONALE[main][0], "next_level": RATIONALE[main][1],
            "strengths": text["strengths"], "corrections": corrections,
            "vocabulary": rng.sample(text["vocabulary"], 5), "practice": practice,
        },
        "technical": {
            "summary": T("Right direction and practical choices; add numbers and say what each choice costs." if t < .6 else "Concrete answers with trade-offs; the next step is to start from requirements and numbers.",
                         "Boa direção e escolhas práticas; acrescente números e diga o que cada escolha custa." if t < .6 else "Respostas concretas e com trade-offs; o próximo passo é começar pelos requisitos e pelos números."),
            "dimensions": dims, "questions": questions,
            "strengths": [T("You start from a diagnosis or a measurement before proposing changes.", "Você parte de um diagnóstico ou de uma medição antes de propor mudanças."),
                          T("Your examples come from situations you can explain in detail.", "Seus exemplos vêm de situações que você consegue detalhar.")],
            "study": text["study"],
        },
        "transcript": turns, "transcript_recorded": True, "demo": True,
    }
    return d, text


# Details of the older texts that would contradict the person of the month, or quotes that the plan corrects.
SAME_PERSON = {
    "deadlocks": [('"so I would"', '"So I would"')],
    "rag": [("since ten years", "since eight years"), ("for ten years", "for eight years"), ("Ten years", "Eight years"), ("Dez anos", "Oito anos"), ("ten years", "eight years")],
    "slow_page": [("company of logistics", "company of payments"), ('\\"less than one second\\"', '\\"under a second\\"'), ("logistics", "payments"), ("logística", "pagamentos"),
                  ("drivers", "stores"), ("list very big of deliveries", "list very big of payments"), ("big list of deliveries", "big list of payments"),
                  ("delivery list", "payment list"), ("Lista de entregas", "Lista de pagamentos"), ("lista de entregas", "lista de pagamentos")],
}


def build_month(n, plan, month, name, rng, texts):
    """One interview of the plan in month_texts.py: levels and scores are written there, not drawn."""
    import month_texts as mt
    day, clock, what, keep, levels, target = plan[n]
    known = what if isinstance(what, str) else what.__name__
    text = texts[what]() if isinstance(what, str) else what()
    if known in SAME_PERSON:
        raw = json.dumps(text, ensure_ascii=False)
        for a, b in SAME_PERSON[known]:
            raw = raw.replace(a, b)
        text = json.loads(raw)
    t = n / (len(plan) - 1)
    start = datetime.strptime(f"{month}-{day:02d} {clock}", "%Y-%m-%d %H:%M").replace(second=rng.randrange(60)).astimezone()
    every = text["corrections"]
    chosen = sorted(rng.sample(range(len(every)), keep)) if keep else range(len(every))
    corrections = [every[i] for i in chosen]
    said = [[i, c] for i, c in text["turns"]]
    for i, c in enumerate(every):
        if i not in chosen:
            k = int(c["turn"][1:]) - 1
            said[k][1] = said[k][1].replace(c["said"], c["correct"])
    turns = talk(said, start, rng.uniform(60, 85), name)

    levels = dict(zip(("range", "accuracy", "fluency", "interaction", "coherence"), levels.split()))
    ladder = ["A2+", "B1", "B1+", "B2", "B2+", "C1"]
    middle = ladder[round(sum(ladder.index(v) for v in levels.values()) / 5)]
    ex, low = corrections[0]["said"], ladder.index(levels["accuracy"])
    accuracy = (T(f'Basic structures still slip, for example "{ex}".', f'Estruturas básicas ainda escapam, por exemplo "{ex}".') if low < 2 else
                T(f'Good control in short sentences; longer ones still slip, as in "{ex}".', f'Bom controle em frases curtas; as mais longas ainda escapam, como em "{ex}".') if low == 2 else
                T(f'Good control; what remains are details such as "{ex}".', f'Bom controle; o que resta são detalhes como "{ex}".'))
    aspects = {
        "range": T(f'Enough words for the topic, as in "{text["range_quote"]}".', f'Vocabulário suficiente para o tema, como em "{text["range_quote"]}".') if ladder.index(levels["range"]) < 3 else
                 T(f'You find precise ways to say it, as in "{text["range_quote"]}".', f'Você encontra formas precisas de dizer, como em "{text["range_quote"]}".'),
        "accuracy": accuracy,
        "fluency": T(f'You keep talking and start answers well: "{text["flow_quote"]}".', f'Você mantém a fala e começa bem as respostas: "{text["flow_quote"]}".'),
        "interaction": T(f'You react to the interviewer naturally: "{text["talk_quote"]}".', f'Você reage ao entrevistador com naturalidade: "{text["talk_quote"]}".'),
        "coherence": T(f'Ideas follow an order, with links such as "{text["link_quote"]}".', f'As ideias seguem uma ordem, com conectores como "{text["link_quote"]}".'),
    }
    drills = {**PRACTICE, **mt.MORE_PRACTICE}
    patterns = [p for p, _ in Counter(c["pattern"] for c in corrections).most_common() if p in drills][:3]
    why = mt.RATIONALE_B2_PLUS if middle in ("B2+", "C1") else RATIONALE.get(middle, RATIONALE["B1"])

    scores = [q["score"] for q in text["questions"] if q["score"] is not None]
    delta = round(target - sum(scores) / len(scores)) if isinstance(what, str) else 0
    questions = [dict(q, score=None if q["score"] is None else max(0, min(10, q["score"] + delta))) for q in text["questions"]]
    dims = {k: round(max(0, min(10, target + rng.uniform(-.9, .9)))) for k in
            ("requirements", "design", "tradeoffs", "depth", "scale_reliability", "operations", "structure")}
    d = {
        "id": "eti-" + start.strftime("%Y%m%d-%H%M%S"), "started_at": start.isoformat(timespec="seconds"),
        "scenario": text["scenario"], "drawn": [], "title": text["title"], "summary": text["summary"], "areas": text["areas"],
        "mode": "random" if known in ("flash_sale", "deadlocks", "long_form", "ledger") else "directed",
        "focus": {"topics": text["areas"], "technologies": text["tech"]},
        "english": {
            "aspects": {k: {"level": levels[k], "comment": aspects[k]} for k in levels},
            "level_rationale": why[0], "next_level": why[1], "strengths": text["strengths"], "corrections": corrections,
            "vocabulary": text["vocabulary"], "practice": [{"title": drills[p][0], "how": drills[p][1]} for p in patterns],
        },
        "technical": {
            "summary": text.get("tech_summary") or T("Right direction and practical choices; add numbers and say what each choice costs.",
                                                     "Boa direção e escolhas práticas; acrescente números e diga o que cada escolha custa."),
            "dimensions": dims, "questions": questions,
            "strengths": text.get("tech_strengths") or [
                T("You start from a diagnosis or a measurement before proposing changes.", "Você parte de um diagnóstico ou de uma medição antes de propor mudanças."),
                T("Your examples come from situations you can explain in detail.", "Seus exemplos vêm de situações que você consegue detalhar.")],
            "study": text["study"],
        },
        "transcript": turns, "transcript_recorded": True, "demo": True,
    }
    return d, text, t


def measure(d, text, t, rng):
    """A believable pronunciation measurement, with words that are really in the transcript."""
    unclear, words = [], []
    for w in text["sounds"] + list(SOUNDS):
        if len(unclear) == 5:
            break
        if any(u["said"].lower() == w for u in unclear):
            continue
        for turn in d["transcript"]:
            m = re.search(r"\b" + w + r"\b", turn["text"], re.I) if turn["id"][0] == "C" else None
            if m:
                heard, sound, en, pt = SOUNDS[w]
                before = re.split(r"(?<=[.?!]) ", turn["text"][:m.start()])[-1].split()[-10:]
                after = re.split(r"(?<=[.?!]) ", turn["text"][m.end():])[0].strip(" .,;:?!").split()[:10]
                sure = round(rng.uniform(25, 45) + 15 * t)
                unclear.append({"said": m[0], "turn": turn["id"], "before": " ".join(before), "after": " ".join(after),
                                "heard": heard, "clarity": sure, "context": " ".join(before[-4:] + [heard or m[0]] + after[:4])})
                words.append({"said": m[0], "sound": sound, "tip": T(en, pt)})
                break
    clarity = round(min(98, 86 + 9 * t + rng.uniform(-1.5, 1.5)), 1)
    said = sum(len(x["text"].split()) for x in d["transcript"] if x["id"][0] == "C")
    wpm = round(96 + 32 * t + rng.uniform(-6, 6))
    d["english"]["pronunciation"] = {
        "comment": T("Clear and easy to follow; a few technical words still need attention." if clarity >= 92 else
                     "Mostly understandable, but some key words were in doubt. Practise the \"th\" sound and the final consonants.",
                     "Fala clara e fácil de acompanhar; algumas palavras técnicas ainda pedem atenção." if clarity >= 92 else
                     "Dá para entender a maior parte, mas algumas palavras-chave geraram dúvida. Treine o som de \"th\" e as consoantes finais."),
        "words": words}
    return {"clarity": clarity, "words": said, "unclear_per_100": round(max(1, 11 - 7 * t + rng.uniform(-1, 1)), 1),
            "words_per_minute": wpm, "pauses_per_minute": round(max(.5, 5 - 3 * t + rng.uniform(-.5, .5)), 1),
            "seconds": round(said / wpm * 60), "left_out": 0, "unclear": unclear}


# ---------------------------------------------------------------- main

def takes_profile(fn):
    return len(inspect.signature(fn).parameters) >= 2


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder")
    p.add_argument("--count", type=int, default=24)
    p.add_argument("--name", default="Ana")
    p.add_argument("--pick", default="", help="scenarios to keep, separated by commas: " + ", ".join(f.__name__ for f in TEXTS))
    p.add_argument("--month", default="", help="twenty interviews in one month, YYYY-MM, with the level going up")
    a = p.parse_args()
    if a.month and (a.pick or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", a.month)):
        sys.exit("--month takes YYYY-MM and does not go with --pick.")
    names = [f.__name__ for f in TEXTS]
    pick = [x.strip() for x in a.pick.split(",") if x.strip()]
    if set(pick) - set(names) or len(set(pick)) != len(pick):
        sys.exit("--pick takes these names, once each: " + ", ".join(names))
    if pick and a.count < len(TEXTS):
        sys.exit(f"--pick needs --count {len(TEXTS)} or more.")
    if not 1 <= a.count <= 60:
        sys.exit("--count must be from 1 to 60.")
    out = Path(a.folder).expanduser().resolve()
    old = list((out / "interviews").glob(PREFIX + "*.html"))
    real = [f.name for f in old if MARK not in f.read_text(encoding="utf-8")]
    if real or (not old and (out / "index.html").exists()):
        sys.exit(f"This folder has a history that this script did not make. Choose another folder: {out}")

    # nothing may come from the user's own setup
    os.environ["ETI_HOME"] = str(out / ".demo-home")
    os.environ.pop("ETI_REPORTS_DIR", None)
    sys.path.insert(0, str(ROOT / "scripts"))
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        import interview
        import pages
        check, compute = interview.check, interview.compute
    except Exception as e:  # these files may be in the middle of a change
        sys.exit(f"scripts/interview.py and scripts/pages.py are not ready yet ({type(e).__name__}: {e}).")

    rng = random.Random(7)
    now = datetime.now().astimezone()
    bank = json.loads((ROOT / "assets" / "scenarios.json").read_text(encoding="utf-8"))
    base = [f() for f in TEXTS]
    order = rng.sample(range(len(base)), len(base))
    keep = set()
    for k, x in enumerate(pick):  # the first from the beginning of the history, the last from the end
        times = [n for n in range(a.count) if names[order[n % len(order)]] == x]
        keep.add(times[round(k * (len(times) - 1) / max(len(pick) - 1, 1))])
    history, pages_data = [], []
    if a.month:
        import month_texts
        SOUNDS.update(month_texts.MORE_SOUNDS)
        plan = month_texts.PLAN
        jobs = range(len(plan))
    else:
        jobs = schedule(a.count, rng)
    for n, days_ago in enumerate(jobs):
        if a.month:
            d, text, t = build_month(n, plan, a.month, a.name, rng, {f.__name__: f for f in TEXTS})
        else:
            d, text = build(n, a.count, days_ago, order, a.name, now, rng, base)
            t = n / max(a.count - 1, 1)
        person = rng.choice([x for x in bank["personas"] if not history or x["name"] != history[-1]["interviewer"]["name"]])
        d["interviewer"] = {k: person[k] for k in ("name", "role", "gender", "accent")}
        measured = measure(d, text, t, rng) if a.month or n % 3 != 1 else None
        if pick and n not in keep:
            continue
        if pick and not measured:
            measured = measure(d, text, t, random.Random(n))
        turns = d["transcript"]
        problems = check(d, turns, measured)
        if problems:
            sys.exit(f"Invalid demo data ({d['scenario']}):\n- " + "\n- ".join(problems))
        d["coverage"] = interview.coverage(turns)
        d["computed"] = compute(d, turns)
        d["pronunciation"] = measured
        name = "interviews/" + PREFIX + d["started_at"][:16].replace("T", "-").replace(":", "-") + ".html"
        history.append(dict(d, file=name))
        pages_data.append((name, d))

    profile = {"name": a.name, "topics": sorted({x for d in history for x in d["areas"]}),
               "technologies": ["Java", "AWS", "PostgreSQL"]}
    ready = takes_profile(pages.report) and takes_profile(pages.index)
    if not ready:
        print("note: scripts/pages.py does not take the profile yet, so the pages are drawn the old way.")
    extra = (profile,) if ready else ()
    try:
        rendered = [(name, pages.report(d, *extra)) for name, d in pages_data]
        rendered.append(("index.html", pages.index(history, *extra)))
        if a.month:  # the calendar and the streak stay on the day of the last interview, whenever the demo is opened
            clock, (y, m, day) = "const n = new Date(); return Date.UTC(", map(int, history[-1]["started_at"][:10].split("-"))
            html = rendered[-1][1]
            if html.count(clock) != 1:
                sys.exit("assets/ui/app.js reads the date in another way now: update the fixed day of --month.")
            rendered[-1] = ("index.html", html.replace(clock, f"const n = new Date({y}, {m - 1}, {day}); return Date.UTC("))
    except Exception as e:
        sys.exit(f"scripts/pages.py could not draw the pages yet ({type(e).__name__}: {e}).")

    (out / "interviews").mkdir(parents=True, exist_ok=True)
    for f in old:
        f.unlink()
    for name, html in rendered:
        (out / name).write_text(html, encoding="utf-8")
    first, last = history[0]["computed"]["level"], history[-1]["computed"]["level"]
    print(f"{len(history)} interviews from {history[0]['started_at'][:10]} to {history[-1]['started_at'][:10]}, "
          f"level {first} to {last}\nHistory: {out / 'index.html'}")


if __name__ == "__main__":
    main()
