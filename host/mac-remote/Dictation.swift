import Foundation

// Own one hands-free session, independently of the foreground app and input
// transport. Flow cancels a second toggle inside 0.5 s, so short holds finish
// after that window instead of losing their transcript.
struct DictationSession {
    private(set) var began:Double?
    private(set) var finishAt:Double?
    var active:Bool {began != nil}
    mutating func begin(now:Double)->Bool {
        guard !active else{return false}
        began=now;finishAt=nil;return true
    }
    mutating func finish(now:Double) {
        guard let start=began,finishAt==nil else{return}
        finishAt=max(now,start+0.65)
    }
    mutating func takeFinish(now:Double)->Bool {
        guard let due=finishAt,now>=due else{return false}
        began=nil;finishAt=nil;return true
    }
    @discardableResult mutating func cancel()->Bool {
        let wasActive=active;began=nil;finishAt=nil;return wasActive
    }
}

func dictationSelfTest() {
    var s=DictationSession()
    precondition(s.begin(now:10) && !s.begin(now:10.1))
    s.finish(now:10.05);s.finish(now:10.2)
    precondition(s.active && !s.takeFinish(now:10.64))
    precondition(s.takeFinish(now:10.65) && !s.active && !s.takeFinish(now:11))
    precondition(s.begin(now:12));s.finish(now:20)
    precondition(s.takeFinish(now:20))
    precondition(s.begin(now:21) && s.cancel() && !s.cancel())
    s.finish(now:22);precondition(!s.takeFinish(now:23))
    print("PASS: hands-free ownership, duplicate suppression, short-hold finish delay, immediate long-hold finish, cancellation")
}
