let run name =
  (* expect: ocaml.command-exec *)
  let _ = Sys.command ("ls " ^ name) in
  (* expect: ocaml.command-exec *)
  Unix.execvp prog args

(* expect: ocaml.unsafe-unmarshal *)
let load ic = Marshal.from_channel ic

(* expect: ocaml.weak-hash *)
let sum s = Digest.string s

(* expect: ocaml.path-concat *)
let path dir name = Filename.concat dir name

(* expect: ocaml.predictable-tempfile *)
let tmp = Filename.temp_file "app" ".txt"

(* expect: ocaml.hashtable-dos *)
let table = Hashtbl.create 16

(* expect: ocaml.unchecked-access *)
let c = Bytes.unsafe_get buf i
