# Google Drive (Brenda's Chrome, signed in)

## Download the clips folder
Open the folder, select all (cmd+a on the file list), Download. Drive zips it (big folders come as several zips) into ~/Downloads.
Unzip into its own empty folder, copy the media to `<kit>/clips/src/`, drop duplicates (same size and duration;
"copy_" names are often duplicates). iPhone `.MOV` clips are usually HLG HDR; build.py detects and tonemaps them.

## Create the dated folder
In EDITED (ready to post): New > New folder > "<Weekday> <M>/<D> Content". Note its id from the URL.

## Upload (file must be under 10 MB; build.py's drive/ copy already is)
1. Open the dated folder. In javascript_tool, keep the file input Drive creates:
   `const oc=HTMLInputElement.prototype.click; HTMLInputElement.prototype.click=function(){ if(this.type==='file'){document.body.appendChild(this);return;} return oc.call(this)}`
2. Click New, then File upload.
3. `find` "file-input" to get its ref, then `file_upload` with the absolute path.
4. Wait about 8 s and `get_page_text`: the file must be listed with its size. Then tell Brenda it is saved.
