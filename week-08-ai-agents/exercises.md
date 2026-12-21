# Practice: tool-calling agents

1. Ask the six questions in the README and inspect the tool traces. Check the figures against the CSV data.
2. Ask which category other than housing had the highest November spending and request its individual transactions. Which tool did the model choose first? Did it need another call to answer?
3. Change the fictional November food spending by adding a transaction to the CSV. Re-run the same question and verify that the total changes.
4. Ask for data outside the three available months. The agent should explain that the ledger cannot answer.
5. Add a new read-only function that returns the largest transaction in a given month. Register it in the function map, add its schema, and test it.
