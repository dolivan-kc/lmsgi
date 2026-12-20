"""Huellas de respuestas de práctica. El banco del alumno no marca la correcta."""

from __future__ import annotations

import hashlib
import re
import unicodedata

from lib.texto import cifra_unica


def normalizar(texto: str) -> str:
    t = unicodedata.normalize("NFKC", texto).strip().lower()
    t = t.replace("«", "").replace("»", "").replace('"', "").replace("'", "")
    t = re.sub(r"\s+", " ", t)
    t = (
        t.replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
        .replace("ü", "u")
        .replace("ñ", "n")
    )
    return t


def huella(texto: str) -> str:
    return hashlib.sha256(normalizar(texto).encode("utf-8")).hexdigest()


HUELLAS = {
    "ud01-c1": "4189f22e4c6e69a7ed91a3ba6392efe7315d85c1843f8def846a6d34b25ecb83",
    "ud01-c2": "9d5974676fc5a30aea860228928b6d390f6df225e67ee6ff27ee0998dc2a5730",
    "ud01-c3": "bbe2282525f9acb03e9a4c9b9fc7a27ba62fbe3559646fa1433cbbd22e83ef38",
    "ud01-c4": "cc6b69b40bf71fc62e83faa18f2cb716c60f15129aaf013904019e20c2970852",
    "ud01-c5": "03d4fe1e718f5f8d8b080763d47de541967725eda3e673b8b1a2bca60ceda485",
    "ud01-c6": "4065168f251a3928d057b6917ed4f59637591857eedac48a530a0e0feae366b6",
    "ud02-c01": "74d36a664112862f1e42feccc85380602b80e86fdb7f74a69c8d86946a5c5774",
    "ud02-c02": "4d48fba6cf5f7d6abfb35e695f453297870a7a56568ceae968f06d04701b0047",
    "ud02-c03": "471efa7714c22346640cde432bf22ce00dc5aae3bb3a35436a038920ec15db10",
    "ud02-c04": "a1f6c635e651d0a0172d622e5d3bd95de40311b5f54a3cbb4770518dc55f3f79",
    "ud02-c05": "4547994ebadfc38ef31a298e56c892de946318dde4bd30a88256ea6725bf4055",
    "ud02-c06": "72231043bc1807e6f740b235eb7511ecb33255a6a375435631196de8a9750d4b",
    "ud02-c07": "82a3537ff0dbce7eec35d69edc3a189ee6f17d82f353a553f9aa96cb0be3ce89",
    "ud02-c08": "5eff322a1bd4164e1db317c7f60b1b6529b05d692d739317f36720ffd1fc5abe",
    "ud02-c09": "0d6e4079e36703ebd37c00722f5891d28b0e2811dc114b129215123adcce3605",
    "ud02-c10": "d07bce046a93196a8b94f89f54f2f70670474cad4ae05e5499451e547e80f6cd",
    "ud02-c11": "a0eaec5a55dc2f5b2ba523018adc485ff620b9d83509b9f37186a7716e438d21",
    "ud02-c12": "555ea085c9615b08d6a5eda40817d7fb42d11b1644d890f75e9caa8409c2ba31",
    "ud02-c13": "40f4f75857f55e18ee334c12db14be1e1100cd5962c8974cd5a676a369c579bf",
    "ud02-c14": "99bd210565963cf32417399de9503cc79ae2330dcd8a6ea2723bfdaa8b6e68cd",
    "ud02-c15": "85c7631c249ade8a73c688a98647a9d193187c6534e549031796e00f3b5fb1bf",
    "ud02-c16": "36421a9304e61227f41ecf3df917ece97bb842ba70453f498fbb35bd6523abbb",
    "ud03-c1": "15d8b5aa99b1e2c8b76c10520b80794723ff171929104c0ef1f9b6565a675d58",
    "ud03-c2": "c8bc2586cdd87cd6f970fc4262c4bbc49165811788825fbc1ba3366bfde45413",
    "ud03-c3": "923fe53966c6cd9343e11af776cd4b05be315ea4b200b02e4d5dfb0f929b73bf",
    "ud03-c4": "5f9c0ca136e08f65eeaf3fbbc4fa9278db6bea18dcfc0353ab00a4fa3d3be55e",
    "ud03-c5": "850d6ad10c48b939d0e99fecf28d3533c16abfc23d8b7f590d80a06f54343d1d",
    "e2t01": "c0bc1e08f9743b2d50d5f1607503bf4e849af0e729fca896515bea955d70a33e",
    "e2t02": "4d5d95cdfe29e3623b7ae6dea07b9b6473d78043106e2309cccd4086520e6585",
    "e2t03": "bdb89b48ccd0d1433d84bf0cac6a6b92f41c1c0a4134d7a50be5c26dbff016ad",
    "e2t04": "62b67e1f685b7fef51102005dddd27774be3fee38c42965c53aab035d0b6b221",
    "e2t05": "46de6ee1d1df176d6d14ddd8058e9f7c8e7e34f3220db646bc779cb11940ed2b",
    "e2t06": "88ba1128da2be29407d76dae150b1adcd023f3b7be9de2f48263be7ada009cbe",
    "e2t07": "e2e1a9e9a9c3c5269c4536a9679a2d6c0491daf7e24c202b3c8daae4d0aa744b",
    "e2t08": "737528892dbfa3a09b5aef536a2d1795c8099d7cf02c3a2029cc34ae318e36c1",
    "e2t09": "8185151d7b5c7c9c9f6161d3c3de0f35cee549bb9b5fcda1eecfc3d1a1e00edb",
    "e2t10": "58f5ac001c8e44bfa9ccde1de5b2b6b74bdb093d3299811a245f2b562494cce3",
    "e2t11": "0254835cfbc8aa3a62a7c4dd9210d0ee74182d2e23199277aff4c0a4ea11892a",
    "e2t12": "5fa0585e776ff34a6a9073e86db9a2a04ea3617b5c3a38f4954ecab206d9b279",
    "e2c_form_1": "72231043bc1807e6f740b235eb7511ecb33255a6a375435631196de8a9750d4b",
    "e2c_form_2": "82a3537ff0dbce7eec35d69edc3a189ee6f17d82f353a553f9aa96cb0be3ce89",
    "e2c_form_3": "187f20d535e05895d73e3f81e1d30cb80bb807486fee2483af4310c4168baa00",
    "e2c_form_4": "c89b6c3d164a650911703c604c2add0e1d8c0d9ffa448bafbce4bc6fff75903f",
    "e2c_caja_1": "fa2b7af0a811b9acde602aacb78e3638e8506dfead5fe6c3425b10b526f94bdd",
    "e2c_caja_2": "bbf5be7acabd38e82757dd53a02b4d91979e6d3c966a070dd47343ff997d5439",
    "e2c_caja_3": "223a185631470b28f71ce3a97f156fc041ba9f1f2e5339f0461a5a64908a37b3",
    "e2c_caja_4": "2b05d811ea52ac21b28cc43ffbb597cd2f8df37fa7a8329259282b647a863a63",
    "e1t01": "22bb2f0d04c009049e332918e45d25474c20f772f99f1a10889105323780ba54",
    "e1t02": "86571d06c716b2bcf84ba5be5d4e19c1606c96458dc151b57ceb78f13bc78781",
    "e1t03": "d104b8608c13abf7ae155fb9a8d05f12e6c8c6ce6438f9186707d47a426db10e",
    "e1t04": "8fbc73994b578a23b39741b34226a15eb53cdb0f81f024b8289f02cb549cc378",
    "e1t05": "37efcb1b3d3796ec4bd7bccc98b8a908318041b5226ee9ff9a984e664377001a",
    "e1t06": "eacd11c48106e7a8825a66c988de579e109a3e2a5f5fa71d2a7625bd491e48e0",
    "e3t01": "8b59b52b8b92e3c2473b88305b5fd7c1762b19afa63452a9e3cf3decac703eaa",
    "e3t02": "c6cc42837ed0a8041f93ff12c579a4af0dbe702461c97eef069f9f5f8dc4bfab",
    "e3t03": "abd7cc162395cf1530cc5095051a30dd35404e8492822a33c8c3ae18c824f51c",
    "e3t04": "761b7ad8ad439b2855fcbb611331c646ef0870b0631247bba3f3025cb6df5a53",
    "e3t05": "160913060e33e9acb53715d50c600929f278bdde27bf3a448b34d8aabd23c844",
}


def _letra_marcada(texto: str) -> str | None:
    t = (texto or "").strip().lower()
    t = t.replace("opción", "").replace("opcion", "").strip()
    t = t.strip("().").strip()
    if t in {"a", "b", "c", "d"}:
        return t
    return None


def letras_marcadas(texto: str) -> list[str]:
    t = (texto or "").strip().lower()
    if len(t) > 16:
        return []
    halladas = re.findall(r"(?:^|[^a-z])([abcd])(?:[^a-z]|$)", t)
    extra = re.findall(r"\b([abcd])\b", t)
    letras = []
    for x in halladas + extra:
        if x not in letras:
            letras.append(x)
    unica = _letra_marcada(texto)
    if unica and unica not in letras:
        letras.append(unica)
    return letras


def coincide(qid: str, texto: str) -> bool:
    esperada = HUELLAS.get(qid)
    if not esperada:
        return False
    candidatos = {normalizar(texto)}
    n = normalizar(texto)
    candidatos.add(n.replace(" px", "").replace("px", ""))
    if qid in {"ud03-c1"}:
        palabras = set(re.findall(r"[a-z]+", n))
        if palabras >= {"title", "link", "description"} and palabras <= {
            "title",
            "link",
            "description",
            "y",
            "and",
        }:
            candidatos.add("title, link, description")
    if qid in {"ud03-c2"}:
        limpio = n.replace("<", "").replace(">", "").replace("/", "").strip()
        if limpio in {"feed", "el feed", "raiz feed", "la raiz es feed"}:
            candidatos.add("feed")
    if qid in {"ud02-c11", "e2c_caja_1"}:
        cifra = cifra_unica(texto)
        if cifra is not None:
            candidatos.add(str(cifra))
    return any(huella(c) == esperada for c in candidatos)
