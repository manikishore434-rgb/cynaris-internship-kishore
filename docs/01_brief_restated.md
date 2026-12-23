# Client Brief (Restated)

## Problem
Clarivex Legal Services is a 30-lawyer boutique firm in Mumbai focused heavily on contract work. Junior lawyers currently spend three to four hours reading each agreement during first-pass review. Because agreements often run fifty to one hundred pages, manual checking is slow and delays client turnaround.

## What the Client Wants
The firm wants a local language-model assistant that ingests long contracts and produces six structured items:
1. Executive summary of the agreement
2. Main duties assigned to each party
3. Rules for ending the contract
4. Financial or legal penalties
5. Terms for extending or renewing the deal
6. Potentially risky clauses that need closer review

## Constraints
- Must run completely offline with zero cloud API calls to protect confidential client files.
- Testing will start on five sample agreements provided by the firm.
- The tool should expose a command-line interface or a lightweight user interface.
- Only approved local tooling (Python 3.11, Ollama with Mistral or LLaMA3, and LangChain PDF loaders) may be used.

## What Success Looks Like
- Every one of the six required outputs is extracted reliably from long agreements.
- All five sample contracts complete end-to-end offline testing with no external network calls.
- Two Clarivex lawyers score the output quality and reach an average rating of at least 4 out of 5.
- Associates can run the tool easily through a simple interface.
