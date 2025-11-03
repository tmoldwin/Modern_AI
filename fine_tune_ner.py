
"""
Fine-tuning script for Named Entity Recognition (NER)
Step 1: Import a small language model
"""

from transformers import AutoTokenizer, AutoModelForTokenClassification

# DistilBERT is a small, easy-to-download model perfect for learning
MODEL_NAME = "distilbert-base-uncased"

print(f"Loading model: {MODEL_NAME}")
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
print("Tokenizer loaded!")

# For NER, we need a model with token classification head
# We'll specify the number of labels we need (9 for BIO tagging)
model = AutoModelForTokenClassification.from_pretrained(
    MODEL_NAME,
    num_labels=9
)

print("\nModel structure:")
print(model)

print("\nMain components:")
for name, module in model.named_children():
    print(f"  {name}: {type(module).__name__}")

print("\nClassification head (new layer):")
print(model.classifier)
print(f"Input size: {model.config.hidden_size}, Output size: {model.config.num_labels}")

print("\nDistilBERT backbone:")
print(model.distilbert)

print(f"Model loaded! Parameters: {sum(p.numel() for p in model.parameters()):,}")

# Step 2: Create training dataset
print("\nSTEP 2: Creating Training Dataset")

# Define label mappings
label2id = {
    "O": 0,
    "B-PER": 1,  # Beginning of Person
    "I-PER": 2,  # Inside Person
    "B-ORG": 3,  # Beginning of Organization
    "I-ORG": 4,  # Inside Organization
    "B-LOC": 5,  # Beginning of Location
    "I-LOC": 6,  # Inside Location
    "B-MISC": 7, # Beginning of Miscellaneous
    "I-MISC": 8  # Inside Miscellaneous
}

# Training examples: (sentence as list of words, labels as list of tags)
training_data = [
    {
        "tokens": ["Apple", "Inc", "is", "based", "in", "Cupertino", ",", "California"],
        "ner_tags": ["B-ORG", "I-ORG", "O", "O", "O", "B-LOC", "O", "B-LOC"]
    },
    {
        "tokens": ["John", "Smith", "works", "at", "Microsoft", "in", "Seattle"],
        "ner_tags": ["B-PER", "I-PER", "O", "O", "B-ORG", "O", "B-LOC"]
    },
    {
        "tokens": ["The", "conference", "will", "be", "held", "in", "Paris", "in", "2024"],
        "ner_tags": ["O", "O", "O", "O", "O", "O", "B-LOC", "O", "B-MISC"]
    },
    {
        "tokens": ["Sarah", "Connor", "is", "a", "researcher", "at", "MIT"],
        "ner_tags": ["B-PER", "I-PER", "O", "O", "O", "O", "B-ORG"]
    },
    {
        "tokens": ["Google", "announced", "new", "features", "at", "their", "California", "headquarters"],
        "ner_tags": ["B-ORG", "O", "O", "O", "O", "O", "B-LOC", "O"]
    },
    {
        "tokens": ["Elon", "Musk", "founded", "Tesla", "Motors"],
        "ner_tags": ["B-PER", "I-PER", "O", "B-ORG", "I-ORG"]
    },
    {
        "tokens": ["Amazon", "has", "offices", "in", "New", "York", "and", "London"],
        "ner_tags": ["B-ORG", "O", "O", "O", "B-LOC", "I-LOC", "O", "B-LOC"]
    },
    {
        "tokens": ["Tim", "Cook", "is", "the", "CEO", "of", "Apple"],
        "ner_tags": ["B-PER", "I-PER", "O", "O", "O", "O", "B-ORG"]
    },
]

print(f"\nCreated {len(training_data)} training examples")
print("\nExample 1:")
print(f"  Sentence: {' '.join(training_data[0]['tokens'])}")
print(f"  Labels:   {training_data[0]['ner_tags']}")

print("\nExample 2:")
print(f"  Sentence: {' '.join(training_data[1]['tokens'])}")
print(f"  Labels:   {training_data[1]['ner_tags']}")

print("\nDataset ready!")