from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline

model_id = "mistralai/Mistral-7B-Instruct-v0.2"

tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    device_map="auto",
    torch_dtype="auto"
)

pipe = pipeline("text-generation", model=model, tokenizer=tokenizer)

with open("Data/cards.txt", 'r') as f:
    owned_cards = [line.strip() for line in f if line.strip()]

prompt = f"""
I own the following Yu-Gi-Oh! master duel cards:
    {owned_cards}
Please suggest the best deck I can build from these cards, including Extra Deck if needed. Format: TCG Advanced.
"""

print(len(prompt))

output = pipe(prompt, max_new_tokens=500, truncation=False)
print(output[0]["generated_text"])
