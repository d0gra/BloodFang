let run () =
  let _ = Sys.command "ls -l" in
  Unix.execvp "ls" [| "ls" |]

let load ic = Yojson.Safe.from_channel ic

let sum s = Digestif.SHA256.digest_string s

let path = Filename.concat "/var/app" "data.txt"

let (tmp, oc) = Filename.open_temp_file "app" ".txt"

let table = Hashtbl.create ~random:true 16

let c = Bytes.get buf i
