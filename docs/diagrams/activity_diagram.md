# Activity Diagram — User Translates and Reviews a Sign

```mermaid
flowchart TD
    Start([Start]) --> Login{Logged in?}
    Login -->|No| Auth[Register / Log In]
    Auth --> Open
    Login -->|Yes| Open[Open Translator Page]
    Open --> Input{Input method?}
    Input -->|Type| Type[Type text]
    Input -->|Voice| Voice[Speak — Web Speech API transcribes]
    Type --> Submit[Click Translate]
    Voice --> Submit
    Submit --> Wait[Pipeline processes request]
    Wait --> Show[Display gloss, confidence,<br/>English text]
    Show --> Play[Avatar plays animation sequence]
    Play --> Decision{User action?}
    Decision -->|Replay| Play
    Decision -->|Listen| TTS[Text-to-speech reads English aloud]
    Decision -->|Favorite| Fav[Save to favorites]
    Decision -->|Download| DL{Format?}
    DL -->|Gloss text| DLTxt[Download .txt]
    DL -->|PDF report| DLPdf[Download .pdf]
    Decision -->|Rate| FB[Open feedback modal]
    FB --> FBSubmit[Submit correct/incorrect +<br/>optional corrections]
    FBSubmit --> End
    TTS --> Decision
    Fav --> Decision
    DLTxt --> Decision
    DLPdf --> Decision
    Decision -->|Done| End([End])
```
