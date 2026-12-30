#[repr(C)]
struct Entry {
    id: u16,
    kind: u8,
    ticks: u32,
}

fn main() {
    let entry = Entry {
        id: 7,
        kind: 2,
        ticks: 90,
    };
    assert_eq!((entry.id, entry.kind, entry.ticks), (7, 2, 90));
    // TODO: 필드 오프셋, 구조체 크기, 배열 원소 간격을 검사한다.
}
