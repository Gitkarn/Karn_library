use std::cell::RefCell;
use std::rc::Rc;

type SharedLog = Rc<RefCell<Vec<&'static str>>>;

fn append(log: &SharedLog, message: &'static str) -> bool {
    let _ = (log, message);
    todo!("return whether the message was added");
}

fn main() {
    let first: SharedLog = Rc::new(RefCell::new(Vec::new()));
    // TODO: 두 번째 소유자를 만든 뒤 두 별칭에서 append를 호출한다.
    // TODO: 읽기 가드를 유지하면서 append가 실패하는지 검사한다.
    // TODO: 가드를 반납한 뒤 같은 메시지를 다시 추가하고 벡터를 확인한다.
    let _ = (first, append);
}
