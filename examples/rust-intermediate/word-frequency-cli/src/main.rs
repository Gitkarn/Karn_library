use std::{
    env, fs,
    io::{self, Write},
    path::{Path, PathBuf},
    process::ExitCode,
};
use word_frequency::word_frequencies;

// --8<-- [start:read]
fn read_input(path: &Path) -> Result<String, String> {
    let bytes =
        fs::read(path).map_err(|error| format!("cannot read {}: {error}", path.display()))?;
    String::from_utf8(bytes).map_err(|_| format!("input is not valid UTF-8: {}", path.display()))
}
// --8<-- [end:read]

fn write_rows(mut output: impl Write, rows: &[(String, usize)]) -> io::Result<()> {
    for (word, count) in rows {
        writeln!(output, "{count}\t{word}")?;
    }
    output.flush()
}

// --8<-- [start:run]
fn run() -> Result<(), String> {
    let mut args = env::args_os().skip(1);
    let path = match (args.next(), args.next()) {
        (Some(path), None) => PathBuf::from(path),
        _ => return Err("usage: word-frequency <UTF-8 file>".to_owned()),
    };

    let text = read_input(&path)?;
    let rows = word_frequencies(&text);
    write_rows(io::stdout().lock(), &rows).map_err(|error| format!("cannot write output: {error}"))
}

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(message) => {
            eprintln!("{message}");
            ExitCode::FAILURE
        }
    }
}
// --8<-- [end:run]
