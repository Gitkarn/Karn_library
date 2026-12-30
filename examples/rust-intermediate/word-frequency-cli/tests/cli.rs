// --8<-- [start:command]
use std::{
    ffi::OsStr,
    fs, io,
    path::{Path, PathBuf},
    process::{Command, Output},
    sync::atomic::{AtomicUsize, Ordering},
};

fn run(args: &[&OsStr]) -> Output {
    Command::new(env!("CARGO_BIN_EXE_word-frequency"))
        .args(args)
        .output()
        .expect("start word-frequency")
}
// --8<-- [end:command]

struct ScratchDir(PathBuf);

impl ScratchDir {
    fn new() -> Self {
        static NEXT: AtomicUsize = AtomicUsize::new(0);
        loop {
            let id = NEXT.fetch_add(1, Ordering::Relaxed);
            let path =
                std::env::temp_dir().join(format!("word-frequency-{}-{id}", std::process::id()));
            match fs::create_dir(&path) {
                Ok(()) => return Self(path),
                Err(error) if error.kind() == io::ErrorKind::AlreadyExists => continue,
                Err(error) => panic!("create temporary directory: {error}"),
            }
        }
    }
}

impl Drop for ScratchDir {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

// --8<-- [start:success]
#[test]
fn prints_sorted_utf8_counts() {
    let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("fixtures/sample.txt");
    let output = run(&[path.as_os_str()]);
    assert!(output.status.success());
    assert_eq!(output.stdout, include_bytes!("../fixtures/sample.expected"));
    assert!(output.stderr.is_empty());
}
// --8<-- [end:success]

// --8<-- [start:missing]
#[test]
fn reports_missing_file() {
    let dir = ScratchDir::new();
    let path = dir.0.join("missing.txt");
    let output = run(&[path.as_os_str()]);
    assert_eq!(output.status.code(), Some(1));
    assert!(output.stdout.is_empty());
    let error = String::from_utf8(output.stderr).expect("UTF-8 diagnostic");
    assert!(error.starts_with("cannot read "));
    assert!(error.contains("missing.txt"));
}
// --8<-- [end:missing]

#[test]
fn rejects_invalid_utf8() {
    let dir = ScratchDir::new();
    let path = dir.0.join("invalid_utf8.txt");
    fs::write(&path, b"word\xff").expect("write invalid UTF-8");
    let output = run(&[path.as_os_str()]);
    assert_eq!(output.status.code(), Some(1));
    assert!(output.stdout.is_empty());
    assert!(output.stderr.starts_with(b"input is not valid UTF-8: "));
}

#[test]
fn rejects_missing_and_extra_arguments() {
    for args in [&[][..], &[OsStr::new("one"), OsStr::new("two")][..]] {
        let output = run(args);
        assert_eq!(output.status.code(), Some(1));
        assert!(output.stdout.is_empty());
        assert_eq!(output.stderr, b"usage: word-frequency <UTF-8 file>\n");
    }
}

#[test]
fn empty_file_produces_no_output() {
    let dir = ScratchDir::new();
    let path = dir.0.join("empty file.txt");
    fs::write(&path, b"").expect("write empty input");
    let output = run(&[path.as_os_str()]);
    assert!(output.status.success());
    assert!(output.stdout.is_empty());
    assert!(output.stderr.is_empty());
}

#[cfg(unix)]
#[test]
fn opens_non_utf8_path() {
    use std::os::unix::ffi::OsStrExt;

    let dir = ScratchDir::new();
    let path = dir.0.join(OsStr::from_bytes(b"input-\xff.txt"));
    fs::write(&path, "한글").expect("write UTF-8 input");
    let output = run(&[path.as_os_str()]);
    assert!(output.status.success());
    assert_eq!(output.stdout, "1\t한글\n".as_bytes());
}
