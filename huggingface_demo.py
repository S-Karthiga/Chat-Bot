
from transformers import pipeline

print("Loading Hugging Face model...")

classifier = pipeline(
    "sentiment-analysis",
    model="distilbert/distilbert-base-uncased-finetuned-sst-2-english"
)

text = input("Enter a sentence: ")

result = classifier(text)

print("\nHugging Face Result:")
print(result)
