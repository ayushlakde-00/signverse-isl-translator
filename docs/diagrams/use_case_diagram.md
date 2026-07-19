# Use Case Diagram

```mermaid
flowchart LR
    Guest((Guest))
    User((Registered<br/>User))
    Admin((Administrator))

    subgraph System["ISL Translator System"]
        UC1([Register / Log In])
        UC2([Translate Text to ISL])
        UC3([View 3D Avatar Signing])
        UC4([View Translation History])
        UC5([Search / Filter History])
        UC6([Favorite a Translation])
        UC7([Submit Feedback])
        UC8([View Personal Analytics])
        UC9([Adjust Avatar Speed / Theme])
        UC10([Enable Accessibility Options])
        UC11([Download PDF Report])
        UC12([Download Gloss Text])
        UC13([Listen via Text-to-Speech])
        UC14([Use Voice Input])
        UC15([Browse History Offline])
        UC16([Manage Users])
        UC17([View Audit Log])
        UC18([Manage Sign Dictionary])
        UC19([View Global Analytics])
        UC20([Review Feedback])
    end

    Guest --> UC1
    User --> UC2
    User --> UC3
    User --> UC4
    User --> UC5
    User --> UC6
    User --> UC7
    User --> UC8
    User --> UC9
    User --> UC10
    User --> UC11
    User --> UC12
    User --> UC13
    User --> UC14
    User --> UC15

    Admin --> UC16
    Admin --> UC17
    Admin --> UC18
    Admin --> UC19
    Admin --> UC20
    Admin -. inherits .-> User

    UC2 -.includes.-> UC3
```

Admin inherits every User use case (an admin account can also translate,
favorite, etc.) plus the five admin-only use cases.
