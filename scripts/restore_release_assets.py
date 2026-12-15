"""Restore the three runtime assets downloaded from the project's GitHub release."""
import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def safe_members(archive, destination):
    destination=destination.resolve()
    assert destination.is_relative_to(ROOT.resolve()), 'Destination outside project.'
    for member in archive.infolist():
        target=(destination/member.filename).resolve()
        if not target.is_relative_to(destination):
            raise ValueError('Unsafe archive member: '+member.filename)
    return archive.infolist()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets',type=Path,default=ROOT/'release-assets')
    parser.add_argument('--check-only',action='store_true')
    args=parser.parse_args()
    manifest=json.loads((ROOT/'docs/release_assets.json').read_text(encoding='utf-8'))
    # Verify all inputs before changing installation files.
    for asset in manifest['assets']:
        path=args.assets/asset['name']
        if not path.is_file():raise SystemExit('Missing asset: '+str(path))
        with path.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
        if digest!=asset['sha256']:raise SystemExit('Checksum mismatch: '+asset['name'])
        if asset['kind']=='zip':
            with zipfile.ZipFile(path) as archive:
                safe_members(archive,ROOT/asset['destination'])
        print('Verified: '+asset['name'])
    if args.check_only:return
    for asset in manifest['assets']:
        source=args.assets/asset['name'];destination=ROOT/asset['destination']
        if not destination.resolve().is_relative_to(ROOT.resolve()):raise SystemExit('Destination outside project.')
        if asset['kind']=='file':
            destination.parent.mkdir(parents=True,exist_ok=True)
            if source.resolve()!=destination.resolve():shutil.copyfile(source,destination)
        else:
            destination.mkdir(parents=True,exist_ok=True)
            with zipfile.ZipFile(source) as archive:
                archive.extractall(destination,members=safe_members(archive,destination))
    print('Runtime restored. Install requirements.txt, then start_model.ps1 and run_app.ps1.')

if __name__=='__main__':main()
