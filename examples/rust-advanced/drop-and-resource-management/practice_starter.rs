struct Permit<'a> {
    busy: &'a mut bool,
}

impl Drop for Permit<'_> {
    fn drop(&mut self) {
        let _ = &self.busy;
        // TODO: 예약을 반환한다.
    }
}

fn acquire(busy: &mut bool) -> Result<Permit<'_>, &'static str> {
    let _ = busy;
    todo!("reserve an available slot")
}

fn process(busy: &mut bool, input: &str) -> Result<u32, &'static str> {
    let _permit = acquire(busy)?;
    input.parse().map_err(|_| "invalid number")
}

fn main() {
    // TODO: 중복 예약 거부, 조기 반환 뒤 복구, 정상 처리 뒤 반환을 검사한다.
    let _ = process;
}
