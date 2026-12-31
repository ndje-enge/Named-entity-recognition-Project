# Finding people, places and dates in historical texts

The CNAM (Conservatoire national des arts et métiers) wants to build a database of historical people and their relations from archives. The first step is to find who is mentioned in a text, where and when. This group project, made in partnership with the CNAM, compares two tools for this task: spaCy and CamemBERT.

![Entities found by CamemBERT](Visu%20NER.png)

## Result

The tools are tested on the French Wikipedia page on Henri IV. In 13 paragraphs, the 110 expected entities were marked to serve as a reference.

| Method | Precision | Recall | F1 |
|--------|-----------|--------|----|
| spaCy, small model | 0.82 | 0.69 | 0.75 |
| spaCy, large model | 0.85 | 0.70 | 0.77 |
| CamemBERT | 0.86 | 0.94 | 0.90 |
| People and places from spaCy, dates from CamemBERT | 0.86 | 0.85 | 0.86 |
| CamemBERT completed by spaCy | 0.85 | 0.94 | 0.89 |

CamemBERT alone is the best choice here. Combining it with spaCy does not help, because spaCy finds almost nothing that CamemBERT missed.

## Choices

spaCy: it is fast and runs on any computer, which matters for large archives. Its French models do not find dates.

CamemBERT: it is trained on French, and the version used here also finds dates, which are essential to historians. It is slower and heavier.

Combining by position: the first version paired the entities of the two models in their order of appearance. As the models do not find the same entities, the pairs were wrong. They are now matched by their position in the text.

A marked reference: counting the entities does not say if they are right. The passage in `reference.txt` is short, but it shows which errors each model makes. For example, CamemBERT often takes the word "roi" alone for a person.

## Files

- `Spacy combined with Camembert.ipynb`: the comparison above
- `SpacyWIKI.ipynb`: small and large spaCy models, in French and English
- `entities.py`: functions shared by the notebooks
- `reference.txt`: the marked passage
- `camembert_entities.csv`: saved results of CamemBERT, to avoid downloading the model
- `Presentation.pptx`: presentation of the project

## Running it

```bash
pip install -r requirements.txt
python -m spacy download fr_core_news_sm
python -m spacy download fr_core_news_lg
python -m spacy download en_core_web_sm
python -m spacy download en_core_web_lg
jupyter notebook
```

## Limits

The reference covers one modern text and was not checked by a historian. Real archives have old spelling and scanning errors, and would be harder. The next step is to link the names to the right person: "Henri", "Henri IV" and "Henri de Navarre" are the same man.
