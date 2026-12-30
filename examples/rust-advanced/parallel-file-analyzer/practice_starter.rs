use std::path::PathBuf;

fn main() {
    let folder = PathBuf::from("examples/rust-advanced/parallel-file-analyzer/fixtures");
    let paths = [folder.join("beta.csv"), folder.join("alpha.csv")];
    println!("files={}", paths.len());
}
