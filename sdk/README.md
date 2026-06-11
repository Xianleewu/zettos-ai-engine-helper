# zettos-ai (Python SDK)

Python client for the local Zettos AI Engine HTTP API. Talks to an engine
already running on your device (default `http://127.0.0.1:5000`).

## Install

    pip install -e .

## Quickstart

    from zettos_ai import ZettosAIClient

    client = ZettosAIClient()  # or ZettosAIClient(base_url="http://<DEVICE_IP>:5000")

    print(client.ping())
    print(client.status())

    # LLM chat (model must be loaded; see client.management.load_model)
    print(client.llm.chat("<INSTANCE_ID>", "Hello"))

    # Streaming
    for token in client.llm.chat_stream("<INSTANCE_ID>", [{"role": "user", "content": "Hi"}]):
        print(token, end="", flush=True)

    # Embeddings / OCR / ASR / rerank / async tasks
    vec = client.embeddings.text("<INSTANCE_ID>", "some text")
    ocr = client.ocr.recognize("<INSTANCE_ID>", source_path="<IMG>/a.png")

## Configuration

`base_url` resolves as: constructor arg > `ZETTOS_AI_BASE_URL` env > default
`http://127.0.0.1:5000`.

See `../docs/contract/http-contract.md` for the full API contract.
