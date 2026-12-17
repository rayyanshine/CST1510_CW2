from openai import OpenAI, OpenAIError

AI_PROVIDER = "groq"
AI_SETTINGS = {
    "groq":   {"base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-20b"},
    "openai": {"base_url": None,                              "model": "gpt-4o-mini"},
}

SYSTEM_PROMPT = (
    "You are a careful data assistant inside a small app. You are given a summary "
    "of the app's dataset. Answer using only that summary. If the summary does not "
    "contain the answer, say so instead of guessing. Keep answers short."
)


def build_data_summary(df, sample_rows=5):
    lines = [f"The dataset has {len(df)} rows and these columns: {', '.join(df.columns)}."]

    num_df = df.select_dtypes("number").drop(columns=["row_id"], errors="ignore")
    if not num_df.empty:
        lines.append("Numeric columns (count, mean, min, max):")
        lines.append(num_df.describe().loc[["count", "mean", "min", "max"]].round(2).to_string())

    for col in df.select_dtypes(exclude="number").columns:
        if 1 < df[col].nunique() <= 20:
            counts = df[col].value_counts().head(10)
            lines.append(f"Rows per {col}: " + ", ".join(f"{k}: {v}" for k, v in counts.items()))

    lines.append(f"First {sample_rows} rows:")
    lines.append(df.head(sample_rows).to_string(index=False))
    return "\n".join(lines)


def make_client(api_key):
    cfg = AI_SETTINGS[AI_PROVIDER]
    return OpenAI(api_key=api_key, base_url=cfg["base_url"])


def ask_ai(question, df, api_key=None, history=None, client=None):
    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        client = make_client(api_key)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)},
    ]
    messages += history or []
    messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,
        )
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
    return response.choices[0].message.content
