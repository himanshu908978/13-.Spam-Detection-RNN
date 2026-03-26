import torch
import torch.nn as nn
from pathlib import Path
import re
import string

device = "cuda" if torch.cuda.is_available() else "cpu"
base_dir = Path(__file__).resolve().parent.parent
vocab = torch.load(f"{base_dir}/MODEL/vocab.pth",map_location="cpu")


MAX_LEN = 30

def lower(text):
  return text.lower()

def remove_url(text):
  text = re.sub(r'https?://\S+|www\.\S+','',text)
  return text

def remove_pun(text):
  return text.translate(str.maketrans('', '', string.punctuation))


# tokenizer = get_tokenizer("basic_english")
def tokenizing(text):
  return re.findall(r'\b\w+\b', text)


def encode(tokens):
    encoded = []
    for word in tokens:
        if word in vocab:
            encoded.append(vocab[word])

        else:
            encoded.append(vocab["<UNK>"])
    return encoded


def pad_sequence(seq):
    seq = seq[:MAX_LEN]
    return seq + [0]*(MAX_LEN - len(seq))

def process_text(text):
  text = lower(text)
  text = remove_url(text)
  text = remove_pun(text)
  text = tokenizing(text)
  text = encode(text)
  text = pad_sequence(text)
  tensor = torch.tensor([text],dtype=torch.long)

  return tensor.to(device)







class ActionModel(nn.Module):
  def __init__(self,vocab_size,embed_dim,hidden_dim):
    super().__init__()
    self.embedding = nn.Embedding(vocab_size,embed_dim,padding_idx = 0)
    self.lstm = nn.LSTM(embed_dim,hidden_dim,batch_first = True)
    self.fc = nn.Linear(hidden_dim,1)
    self.dropout = nn.Dropout(p=0.3)

  def forward(self,x):
    x = self.embedding(x)
    _,(hidden,_) = self.lstm(x)
    out = self.fc(self.dropout(hidden[-1]))
    return out

model = ActionModel(len(vocab),200,200).to(device)
state_dict = torch.load(f"{base_dir}/MODEL/13TH_final_model.pth",map_location=device)
model.load_state_dict(state_dict)

model.eval()




def inference(input_text):
  input_text = process_text(input_text)
  with torch.no_grad():
    output = model(input_text)
    probabilities = torch.sigmoid(output.squeeze(1))
    pred_class = ( probabilities> 0.5).int()
    conf = probabilities
  return pred_class.item(),conf.item()