import os
import ssl

import certifi
import httpx
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama


load_dotenv()


def build_http_client() -> httpx.Client:
    cafile = os.getenv("SSL_CERT_FILE")
    if cafile and not os.path.isfile(cafile):
        cafile = None
    if not cafile:
        cafile = certifi.where()
    # Avoid loading system default CAs; use the chosen bundle only.
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.verify_mode = ssl.CERT_REQUIRED
    context.check_hostname = True
    # Work around strict X509 checks for non-compliant TLS inspection certs.
    if hasattr(ssl, "VERIFY_X509_STRICT"):
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    context.load_verify_locations(cafile=cafile)
    return httpx.Client(verify=context, trust_env=False)


def main():
    http_client = build_http_client()
    information = """Elon Reeve Musk (ur. 28 czerwca 1971 w Pretorii[4]) - południowoafrykański przedsiębiorca, założyciel, współzałożyciel lub finansista przedsiębiorstw SpaceX, Tesla, Neuralink, X.com (część firmy PayPal), The Boring Company[5] oraz xAI. Pochodzi z Republiki Południowej Afryki, mieszka i pracuje w Stanach Zjednoczonych (posiada obywatelstwo południowoafrykańskie, kanadyjskie i amerykańskie). Dyrektor generalny i techniczny w SpaceX, dyrektor generalny i główny architekt w Tesla Inc. W styczniu 2021 został uznany najbogatszym człowiekiem świata przez magazyn „Forbes” i agencję Bloomberg﻿[w innych językach][6][7][8]. Od 28 października 2022 właściciel serwisu X (kiedyś „Twitter”). W okresie od 20 stycznia do 28 maja 2025 szef Departamentu Wydajności Rządu﻿[w innych językach] (Department of Government Efficiency, DOGE) w drugim gabinecie Donalda Trumpa. Na dzień 21 grudnia 2025 roku, według magazynu Forbes, jego majątek szacowany jest na 749 miliardów dolarów amerykańskich (USD)[9]."""

    summary_template = """
    Podsumuj poniższy tekst w trzech zwięzłych punktach:
    {information}
    """

    summary_prompt_template = PromptTemplate(
        input_variables=["information"],
        template=summary_template,)

    llm = ChatOpenAI(
        model_name="gpt-5",
        temperature=0,
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        http_client=http_client,
    )
    # llm = ChatOllama(
    #     model="gpt-oss",
    #     temperature=0
    # )

    chain = summary_prompt_template | llm
    response = chain.invoke({"information": information})
    print(response.content)
    http_client.close()

if __name__ == "__main__":
    main()
