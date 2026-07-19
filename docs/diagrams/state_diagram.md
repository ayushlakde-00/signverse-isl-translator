# State Diagram — Avatar Animation Playback

Corresponds to `frontend/src/avatar/animationEngine.js`'s `SequencePlayer`
class and `frontend/src/context/avatarStore.js`.

```mermaid
stateDiagram-v2
    [*] --> Idle: App loads

    Idle --> Idle: CLIP_IDLE loops continuously
    Idle --> Loading: playSequence(animation_sequence) called

    Loading --> PlayingClip: SequencePlayer.loadSequence()

    PlayingClip --> Blending: elapsed < blend_ms and previous clip exists
    Blending --> PlayingClip: blend complete

    PlayingClip --> PlayingClip: advance to next clip in sequence
    PlayingClip --> Finished: index reaches end of sequence

    Finished --> Idle: advanceClip() resets store,<br/>idle loop resumes

    PlayingClip --> PlayingClip: setSpeed() changes playback rate<br/>(effective immediately, no restart)

    note right of Blending
        blendPoses() cross-fades the
        previous clip's tail pose into
        the new clip's pose over blend_ms
    end note

    note right of Finished
        Notifies useAvatarStore so the
        Translator page can show
        "playback complete" state
    end note
```
