use std::{error::Error, num::ParseIntError};

fn main() {
    assert_eq!(" 1 ".trim().parse::<u32>(), Ok(1));
    assert_eq!("0".parse::<u32>(), Ok(0));
    assert!(!(1..=100).contains(&0));

    let error = "four".parse::<u32>().unwrap_err();
    let source: &dyn Error = &error;
    assert!(source.is::<ParseIntError>());

    let result: Result<u32, _> = "four"
        .parse()
        .map_err(|error: ParseIntError| (error, "수량"));
    assert_eq!(result.unwrap_err(), (error, "수량"));
    println!("변환과 범위 검사, 원인과 문맥 확인");
}
