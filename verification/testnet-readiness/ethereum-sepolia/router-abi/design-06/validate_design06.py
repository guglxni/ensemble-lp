#!/usr/bin/env python3
"""Design-06 static validator. Local bytes only; never invokes chain/build/wallet tools."""
from pathlib import Path
import argparse
import collections
import copy
import hashlib
import json
import re
import sys

import jsonschema
from eth_abi import encode as abi_encode
from eth_utils import keccak

BASE_REL = 'verification/testnet-readiness/ethereum-sepolia/router-abi/design-06'
EXAMPLE_REL = 'verification/HOOK-7-ETHEREUM-SEPOLIA-PROPOSED-EXAMPLE-06.json'
DESIGN_REL = 'verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-06.md'
ACCEPTED_REL = 'verification/HOOK-5B-REVIEW-MANIFEST-03.json'
ROUTER_REL = 'verification/HOOK-7-UNIVERSAL-ROUTER-ABI.md'
EVIDENCE_REL = 'verification/testnet-readiness/ethereum-sepolia/router-abi/evidence-manifest.json'
ROUTER_FIXTURES_REL = 'verification/testnet-readiness/ethereum-sepolia/router-abi/router-calldata-fixtures.json'
HOOK6_PRODUCTION_REL = 'verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-03.json'
PROPOSED_REAL_REL = BASE_REL+'/workflow/proposed-manifest-real-shaped.json'
ACCEPTED_REAL_REL = BASE_REL+'/workflow/accepted-manifest-real-shaped.json'
REPORT_REL = BASE_REL+'/validation-report.json'
RERUN_REPORT_REL = BASE_REL+'/validation-report-rerun.json'
FREEZE_REL = BASE_REL+'/design-freeze-06.json'
FREEZE_REPORT_REL = BASE_REL+'/freeze-validation-report.json'
REAL_REVIEW_ROLES = ['runnerSpec','runnerQuality','soliditySpec','solidityQuality']
WRITER_A = ['tools/testnet/README.md','tools/testnet/__init__.py','tools/testnet/artifacts.py','tools/testnet/ethereum_sepolia.py','tools/testnet/evidence.py','tools/testnet/journal.py','tools/testnet/keystore.py','tools/testnet/manifest.py','tools/testnet/plan.py','tools/testnet/rpc.py','tools/testnet/test_ethereum_sepolia_evidence.py','tools/testnet/test_ethereum_sepolia_journal.py','tools/testnet/test_ethereum_sepolia_keystore.py','tools/testnet/test_ethereum_sepolia_manifest.py','tools/testnet/test_ethereum_sepolia_plan.py','tools/testnet/test_ethereum_sepolia_rpc.py']
WRITER_B = ['protocol/script/DeployEthereumSepolia.s.sol','protocol/script/VerifyEthereumSepolia.s.sol','protocol/test/testnet/EthereumSepoliaDeployment.t.sol','protocol/test/testnet/EthereumSepoliaForkLifecycle.t.sol','protocol/test/testnet/EthereumSepoliaNegative.t.sol']
OMITTED_PRODUCTION = ['protocol/src/EnsembleEpochController.sol','protocol/src/EnsembleScoring.sol','protocol/src/libraries/AllocationMath.sol','protocol/src/libraries/CommitReveal.sol','protocol/src/libraries/DirectPositionRegistry.sol','protocol/src/libraries/FixedPointScoring.sol','protocol/src/libraries/ForecastValidation.sol','protocol/src/libraries/OccupancyMath.sol','protocol/src/types/AllocationExecutionTypes.sol','protocol/src/types/EnsembleTypes.sol']
EXPECTED_STAGES = [
 ('S01.libraryForecast','deploy-library','deployer'),('S02.libraryFiveRange','deploy-library','deployer'),('S03.libraryDirectExitExecution','deploy-library','deployer'),('S04.libraryDirectExitLegacy','deploy-library','deployer'),('S05.libraryDirectExitEvidence','deploy-library','deployer'),('S06.libraryDirectExitComparatorMath','deploy-library','deployer'),('S07.tokenA','deploy-token','deployer'),('S08.tokenB','deploy-token','deployer'),('S09.router','deploy-router','deployer'),('S10.scoring','deploy-scoring','deployer'),('S11.hook','deploy-hook','deployer'),('S12.setHook','set-hook','deployer'),('S13.vault','deploy-vault','deployer'),('S14.setVault','set-vault','deployer'),('S15.initializePool','initialize-pool','deployer'),('S16.mintA','mint','deployer'),('S17.mintB','mint','deployer'),('S18.approveVaultA','approve-vault','deployer'),('S19.approveVaultB','approve-vault','deployer'),('S20.approvePermit2A','approve-permit2','deployer'),('S21.approvePermit2B','approve-permit2','deployer'),('S22.permit2RouterA','permit2-approve-router','deployer'),('S23.permit2RouterB','permit2-approve-router','deployer'),('S24.deposit','deposit','deployer'),('S25.openEpoch','open-epoch','deployer'),('S26.commitA','commit','curatorA'),('S27.commitB','commit','curatorB'),('S28.beginReveal','begin-reveal','deployer'),('S29.revealA','reveal','curatorA'),('S30.revealB','reveal','curatorB'),('S31.lockCohort','lock-cohort','deployer'),('S32.applyFiveRange','apply-five-range','deployer'),('S33.swapZeroForOne','swap','deployer'),('S34.swapOneForZero','swap','deployer'),('S35.partialExit','partial-exit','deployer'),('S36.requestClose','request-close','deployer'),('S37.finalize','finalize','deployer'),('S38.removeFiveRange','remove-five-range','deployer'),('S39.fullExit','full-exit','deployer')]


def sha(data): return hashlib.sha256(data).hexdigest()
def canonical(obj): return (json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def compact(obj): return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def hexbytes(value):
    if not isinstance(value,str) or not re.fullmatch(r'0x(?:[0-9a-fA-F]{2})*',value): raise ValueError('invalid hex')
    return bytes.fromhex(value[2:])
def source_root(mapping):
    return sha(b''.join(p.encode()+b'\0'+mapping[p].encode()+b'\n' for p in sorted(mapping,key=lambda x:x.encode())))
def pending_root(paths): return source_root({p:'PENDING_WRITER_IMPLEMENTATION' for p in paths})
def artifact_root(records,field):
    mapped={name:{k:a[field][k] for k in ['path','sha256','abiSha256','creationTemplateSha256','runtimeTemplateSha256']} for name,a in records.items()}
    return sha(compact(mapped))
def dotted(obj,path):
    for part in path.split('.'): obj=obj[part]
    return obj

def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError('duplicate JSON key: '+k)
        out[k]=v
    return out

class Validator:
    def __init__(self,root):
        self.root=root.resolve()
        self.base=self.root/BASE_REL
        self.results=[]
    def path(self,rel):
        if not isinstance(rel,str) or rel.startswith('/') or '..' in rel.split('/'): raise ValueError('unsafe path')
        cur=self.root
        for part in rel.split('/'):
            cur=cur/part
            if cur.is_symlink(): raise ValueError('symlink rejected: '+rel)
        resolved=cur.resolve()
        try: resolved.relative_to(self.root)
        except ValueError: raise ValueError('path escape: '+rel)
        if not cur.is_file(): raise ValueError('not a regular file: '+rel)
        return cur
    def read(self,rel): return self.path(rel).read_bytes()
    def json(self,rel): return json.loads(self.read(rel).decode('utf-8'),object_pairs_hook=unique_pairs)
    def check(self,name,fn):
        try:
            value=fn() if callable(fn) else fn
            if value is False: raise ValueError('condition is false')
            self.results.append({'name':name,'pass':True})
        except Exception as exc:
            self.results.append({'name':name,'pass':False,'error':type(exc).__name__+': '+str(exc)})
    def expect_fail(self,name,fn):
        def control():
            try: fn()
            except Exception: return True
            raise ValueError('negative control unexpectedly passed')
        self.check(name,control)
    def expect_fail_reason(self,name,fn,needle):
        def control():
            try: fn()
            except Exception as exc:
                if needle not in str(exc): raise ValueError('expected reason '+needle+'; got '+str(exc))
                return True
            raise ValueError('negative control unexpectedly passed')
        self.check(name,control)
    def require(self,condition,message='validation failed'):
        if not condition: raise ValueError(message)


def imports(path):
    text=path.read_text()
    text=re.sub(r'/\*.*?\*/','',text,flags=re.S)
    text=re.sub(r'//[^\n]*','',text)
    return re.findall(r'\bimport\s+(?:(?:[^;]*?)\s+from\s+)?["\']([^"\']+)["\']\s*;',text,flags=re.S)

def resolve_import(v,src,spec,remaps):
    if spec.startswith('.'): p=(src.parent/spec).resolve()
    else:
        matches=[(a,b) for a,b in remaps.items() if spec.startswith(a)]
        v.require(matches,'unresolved remapping: '+spec)
        prefix,dest=max(matches,key=lambda x:len(x[0]))
        p=(v.root/dest/spec[len(prefix):]).resolve()
    return p.relative_to(v.root).as_posix()

def abi_type(item):
    kind=item['type']
    if kind.startswith('tuple'):
        suffix=kind[len('tuple'):]
        return '('+','.join(abi_type(x) for x in item['components'])+')'+suffix
    return kind

def split_types(text):
    out=[]; start=0; depth=0
    for i,c in enumerate(text):
        if c=='(': depth+=1
        elif c==')': depth-=1
        elif c==',' and depth==0: out.append(text[start:i]); start=i+1
    out.append(text[start:])
    return out

def normalize_plain(value,kind):
    array=re.search(r'(\[[0-9]*\])+$',kind)
    if array:
        suffix=array.group(0); base=kind[:-len(suffix)]
        # Peel one dimension at a time; fixed and dynamic arrays both become lists.
        first=re.search(r'\[[0-9]*\]$',kind)
        base=kind[:first.start()]
        return [normalize_plain(x,base) for x in value]
    if kind.startswith('('):
        comps=split_types(kind[1:kind.rfind(')')])
        vals=[value[x['name']] for x in []] if False else (list(value.values()) if isinstance(value,dict) else list(value))
        return tuple(normalize_plain(x,t) for x,t in zip(vals,comps))
    if kind.startswith(('uint','int')): return int(value)
    if kind=='bool':
        if not isinstance(value,bool): raise ValueError('noncanonical bool')
        return value
    if kind=='address': return value
    if kind=='string': return value
    if kind.startswith('bytes'): return hexbytes(value) if isinstance(value,str) else value
    return value

def normalize_abi(value,item):
    kind=item['type']
    if kind.startswith('tuple'):
        suffix=kind[len('tuple'):]
        if suffix:
            return [normalize_abi(x,{'type':'tuple','components':item['components']}) for x in value]
        if isinstance(value,dict):
            value=[value[x['name']] for x in item['components']]
        return tuple(normalize_abi(x,c) for x,c in zip(value,item['components']))
    match=re.search(r'\[[0-9]*\]$',kind)
    if match:
        base=kind[:match.start()]
        return [normalize_abi(x,{'type':base}) for x in value]
    return normalize_plain(value,kind)

def function_calldata(signature,args,artifact=None):
    name=signature.split('(',1)[0]
    if artifact is not None:
        candidates=[x for x in artifact['abi'] if x.get('type')=='function' and x.get('name')==name]
        matches=[x for x in candidates if name+'('+','.join(abi_type(i) for i in x['inputs'])+')'==signature]
        if len(matches)!=1: raise ValueError('ABI signature mismatch: '+signature)
        inputs=matches[0]['inputs']
        values=[normalize_abi(x,i) for x,i in zip(args,inputs)]
        types=[abi_type(i) for i in inputs]
    else:
        types=split_types(signature[signature.find('(')+1:-1]) if signature[-2:]!='()' else []
        values=[normalize_plain(x,t) for x,t in zip(args,types)]
    if len(values)!=len(types): raise ValueError('argument count mismatch')
    return keccak(text=signature)[:4]+abi_encode(types,values)

def zero_template(value):
    obj=value['object'] if isinstance(value,dict) else value
    if obj.startswith('0x'): obj=obj[2:]
    refs=value.get('linkReferences',{}) if isinstance(value,dict) else {}
    spans=sorted((r['start'],r['length']) for libs in refs.values() for entries in libs.values() for r in entries)
    out=bytearray(); cursor=0
    for start,length in spans:
        out+=bytes.fromhex(obj[cursor*2:start*2]); out+=bytes(length); cursor=start+length
    out+=bytes.fromhex(obj[cursor*2:])
    return bytes(out)

def linked_creation(artifact,deployments):
    value=artifact['bytecode']; obj=value['object']
    if obj.startswith('0x'): obj=obj[2:]
    refs=value.get('linkReferences',{})
    spans=[]
    for libs in refs.values():
        for library,entries in libs.items():
            for entry in entries:
                address=deployments[library]['address']
                spans.append((entry['start'],entry['length'],hexbytes(address)))
    out=bytearray(); cursor=0
    for start,length,address in sorted(spans):
        if length!=20: raise ValueError('non-address link')
        out+=bytes.fromhex(obj[cursor*2:start*2]); out+=address; cursor=start+length
    out+=bytes.fromhex(obj[cursor*2:])
    return bytes(out)

def constructor_args(artifact,args):
    entries=[x for x in artifact['abi'] if x.get('type')=='constructor']
    if not entries: return b'' if not args else (_ for _ in ()).throw(ValueError('unexpected constructor args'))
    item=entries[0]
    return abi_encode([abi_type(x) for x in item['inputs']],[normalize_abi(x,i) for x,i in zip(args,item['inputs'])])

def rlp(item):
    if isinstance(item,int):
        if item==0: data=b''
        else: data=item.to_bytes((item.bit_length()+7)//8,'big')
        return rlp(data)
    if isinstance(item,list):
        payload=b''.join(rlp(x) for x in item)
        return length_prefix(payload,0xc0,0xf7)
    data=bytes(item)
    if len(data)==1 and data[0]<0x80: return data
    return length_prefix(data,0x80,0xb7)
def length_prefix(data,short,long):
    if len(data)<=55: return bytes([short+len(data)])+data
    n=len(data).to_bytes((len(data).bit_length()+7)//8,'big')
    return bytes([long+len(n)])+n+data

def swap_calldata(pool,hook_address,typed):
    zero=typed['zeroForOne']
    key=(pool['currency0'],pool['currency1'],pool['fee'],pool['tickSpacing'],hook_address)
    swap=(key,zero,int(typed['amountIn']),int(typed['amountOutMinimum']),b'')
    input_currency=pool['currency0'] if zero else pool['currency1']
    output_currency=pool['currency1'] if zero else pool['currency0']
    params=[abi_encode(['((address,address,uint24,int24,address),bool,uint128,uint128,bytes)'],[swap]),
            abi_encode(['address','uint256'],[input_currency,int(typed['amountIn'])]),
            abi_encode(['address','uint256'],[output_currency,int(typed['amountOutMinimum'])])]
    inner=abi_encode(['bytes','bytes[]'],[bytes.fromhex('060c0f'),params])
    return keccak(text='execute(bytes,bytes[],uint256)')[:4]+abi_encode(['bytes','bytes[]','uint256'],[b'\x10',[inner],int(typed['deadline'])])

def router_fixture_calldata(values,zero):
    pool={'currency0':values['currency0'],'currency1':values['currency1'],'fee':values['fee'],'tickSpacing':values['tickSpacing']}
    typed={'zeroForOne':zero,'amountIn':values['amountIn'],'amountOutMinimum':values['amountOutMinimum'],'deadline':values['deadline']}
    return swap_calldata(pool,values['hooks'],typed)

def validate_design_review(doc,freeze,freeze_bytes):
    expected={'schema','verdict','review','synthetic','executable','designFreezeRootSha256','design06Path','design06Sha256','example06Sha256','schemaSha256','sourceInventorySha256','validationReportSha256','existingSourceSetRootSha256','retainedArtifactSetRootSha256','routerAbiResolutionSha256','pendingWriterFilesRootSha256','bindsProposedManifest','proposedManifestSha256','bindsFinalExecutionManifest','finalExecutionManifestSha256'}
    if set(doc)!=expected: raise ValueError('design review keys')
    if doc['designFreezeRootSha256']!=sha(freeze_bytes) or doc['design06Sha256']!=freeze['design06']['sha256']: raise ValueError('design binding')
    if doc['bindsProposedManifest'] or doc['proposedManifestSha256'] is not None or doc['bindsFinalExecutionManifest'] or doc['finalExecutionManifestSha256'] is not None: raise ValueError('forward binding')
def validate_proposed(doc,design_review_bytes,source_root_value,artifact_root_value):
    expected={'schema','status','synthetic','executable','designReview','sourceSetRootSha256','artifactSetRootSha256','sourceFilesComplete','artifactsCurrentForToyFixture'}
    if set(doc)!=expected: raise ValueError('proposed keys/self or forward hash')
    if doc['designReview']['sha256']!=sha(design_review_bytes): raise ValueError('design review hash')
    if doc['sourceSetRootSha256']!=source_root_value or doc['artifactSetRootSha256']!=artifact_root_value: raise ValueError('root binding')
def validate_writer_review(doc,proposed_bytes,source_root_value,artifact_root_value):
    if doc['proposedManifestSha256']!=sha(proposed_bytes): raise ValueError('proposed hash')
    if doc['sourceSetRootSha256']!=source_root_value or doc['artifactSetRootSha256']!=artifact_root_value: raise ValueError('root hash')
    if doc['bindsFinalExecutionManifest'] or doc['finalExecutionManifestSha256'] is not None: raise ValueError('forward final binding')
def validate_final(doc,proposed_bytes):
    expected={'schema','status','synthetic','executable','finalizedFrom'}
    if set(doc)!=expected: raise ValueError('final contains self/review hash')
    if doc['finalizedFrom']['proposedManifestSha256']!=sha(proposed_bytes): raise ValueError('final proposed binding')
def validate_ledger(doc,proposed_bytes,final_bytes,review_bytes):
    if doc['proposedManifestSha256']!=sha(proposed_bytes) or doc['finalExecutionManifestSha256']!=sha(final_bytes): raise ValueError('ledger manifest binding')
    for role,data in review_bytes.items():
        if doc['reviews'][role]['sha256']!=sha(data): raise ValueError('ledger review binding '+role)
    if doc['publicationApproved'] or doc['submissionApproved'] or doc['executable']: raise ValueError('forbidden approval')

def manifest_schema_errors(schema,doc):
    return [e.json_path+': '+e.message for e in jsonschema.Draft202012Validator(schema,format_checker=jsonschema.FormatChecker()).iter_errors(doc)]

def crossfield_manifest(v,doc,inventory,accepted,proposed_fixture=None,review_doc_overrides=None):
    review_doc_overrides=review_doc_overrides or {}
    status=doc['status']; sources=doc['sources']; rb=doc['reviewBinding']
    files=inventory['files']; mapping={x['path']:x['sha256'] for x in files}
    # This check deliberately precedes inventory count/hash checks for the isolated omission control.
    for path,expected_hash in accepted['files'].items():
        if path not in mapping: raise ValueError('accepted-47 omission: '+path)
        if mapping[path]!=expected_hash: raise ValueError('accepted-47 hash mismatch: '+path)
    if rb['design06']['path']!=DESIGN_REL or rb['design06']['sha256']!=sha(v.read(DESIGN_REL)): raise ValueError('design 06 binding')
    if sources['inventoryPath']!=BASE_REL+'/source-inventory.json': raise ValueError('inventory path')
    if sources['existingRootHash']!=source_root(mapping): raise ValueError('existing source root')
    if sources['existingFileCount']!=214 or sources['executionFileCount']!=235: raise ValueError('source counts')
    if status=='PROPOSED_EXAMPLE_NON_EXECUTABLE':
        pending=sources.get('pendingWriterFiles')
        if not isinstance(pending,list) or len(pending)!=21: raise ValueError('pending writer count')
        pending_paths=[x['path'] for x in pending]
        if len(set(pending_paths))!=21: raise ValueError('pending writer path uniqueness assertion')
        if any(x['sha256'] is not None or x['status']!='PENDING_WRITER_IMPLEMENTATION' for x in pending): raise ValueError('pending writer assertion')
        inventory_pending=inventory['pendingWriterFiles']
        if pending!=inventory_pending: raise ValueError('pending writer ordered path/owner assertion: example must equal inventory')
        example_pending_root=pending_root(pending_paths)
        if sources.get('pendingWriterFilesRootSha256')!=example_pending_root: raise ValueError('pending writer root assertion: example list mismatch')
        inventory_pending_root=pending_root([x['path'] for x in inventory_pending])
        if example_pending_root!=inventory_pending_root or inventory['pendingWriterFilesRootSha256']!=inventory_pending_root: raise ValueError('pending writer root assertion: inventory mismatch')
        if sources.get('executionRootHash') is not None: raise ValueError('pending execution root assertion: non-null while writers pending')
        if rb.get('executionArtifactSetRootSha256') is not None: raise ValueError('pending execution artifact root assertion')
        if any(a['execution']['sha256'] is not None or a['execution']['status']!='PENDING_IMPLEMENTATION_BUILD' for a in doc['artifacts'].values()): raise ValueError('pending build assertion')
        if rb['designReview']['status']!='PENDING_DESIGN_REVIEW' or rb['designReview']['sha256'] is not None: raise ValueError('pending design review assertion')
        if rb['hook6Acceptance']['status']!='PENDING_FINAL_INTEGRATED_ACCEPTANCE' or rb['hook6Acceptance']['sha256'] is not None: raise ValueError('pending HOOK-6 assertion')
        if rb.get('finalizedFrom') is not None or 'writerReviews' in rb or 'finalExecutionBindings' in rb: raise ValueError('pending final binding assertion')
        return True
    if status not in ['PROPOSED_FREEZE','ACCEPTED_FOR_EXECUTION']: raise ValueError('unknown manifest status')
    if 'pendingWriterFiles' in sources or 'pendingWriterFilesRootSha256' in sources: raise ValueError('writer implementation assertion: pending placeholders present')
    writers=sources.get('writerFiles')
    if not isinstance(writers,dict) or len(writers)!=21: raise ValueError('writer implementation assertion: exactly 21 required')
    for path,record in writers.items():
        if record.get('status')!='IMPLEMENTED' or record.get('sha256') is None:
            raise ValueError('writer implementation assertion: pending writer '+path)
    expected_writers={BASE_REL+f'/workflow/inputs/writers/writer-{i:02d}.txt' for i in range(1,22)}
    if set(writers)!=expected_writers: raise ValueError('writer implementation assertion: fixture path set mismatch')
    writer_hashes={}
    for path,record in writers.items():
        data=v.read(path)
        if sha(data)!=record['sha256']: raise ValueError('writer implementation assertion: hash mismatch '+path)
        writer_hashes[path]=record['sha256']
    if sources.get('writerFilesRootSha256')!=source_root(writer_hashes): raise ValueError('writer implementation assertion: writer root')
    if sources.get('executionRootHash') is None: raise ValueError('execution source root assertion: null')
    if sources['executionRootHash']!=source_root({**mapping,**writer_hashes}): raise ValueError('execution source root assertion: mismatch')
    if len(doc['artifacts'])!=12: raise ValueError('current artifact assertion: count')
    for name,artifact in doc['artifacts'].items():
        execution=artifact['execution']
        if execution['status']!='CURRENT_BUILD_VALIDATED' or any(execution[k] is None for k in ['sha256','abiSha256','creationTemplateSha256','runtimeTemplateSha256']):
            raise ValueError('current artifact assertion: pending '+name)
        expected_path=BASE_REL+'/workflow/inputs/current-artifacts/'+name+'.json'
        if execution['path']!=expected_path: raise ValueError('current artifact assertion: non-fixture path '+name)
        raw=v.read(execution['path']); current=json.loads(raw.decode(),object_pairs_hook=unique_pairs)
        if sha(raw)!=execution['sha256'] or sha(compact(current['abi']))!=execution['abiSha256'] or sha(zero_template(current['bytecode']))!=execution['creationTemplateSha256'] or sha(zero_template(current['deployedBytecode']))!=execution['runtimeTemplateSha256']:
            raise ValueError('current artifact assertion: hash mismatch '+name)
    if rb.get('executionArtifactSetRootSha256') is None: raise ValueError('current artifact root assertion: null')
    if rb['executionArtifactSetRootSha256']!=artifact_root(doc['artifacts'],'execution'): raise ValueError('current artifact root assertion: mismatch')
    design=rb['designReview']
    if design['status']!='PASS' or design['sha256'] is None: raise ValueError('design review assertion: not PASS')
    if sha(v.read(design['path']))!=design['sha256']: raise ValueError('design review assertion: path/hash')
    design_doc=v.json(design['path'])
    if design_doc.get('verdict')!='PASS': raise ValueError('design review assertion: fixture verdict')
    hook6=rb['hook6Acceptance']
    if hook6['status']!='ACCEPTED' or hook6['sha256'] is None: raise ValueError('hook6 acceptance assertion: not ACCEPTED')
    if sha(v.read(hook6['path']))!=hook6['sha256']: raise ValueError('hook6 acceptance assertion: path/hash')
    if v.json(hook6['path']).get('status')!='ACCEPTED': raise ValueError('hook6 acceptance assertion: fixture status')
    if status=='PROPOSED_FREEZE':
        if rb.get('finalizedFrom') is not None or 'writerReviews' in rb or 'finalExecutionBindings' in rb: raise ValueError('proposed final binding assertion')
        return True
    reviews=rb.get('writerReviews')
    if not isinstance(reviews,dict) or set(reviews)!=set(REAL_REVIEW_ROLES): raise ValueError('writer review assertion: four PASS reviews required')
    if proposed_fixture is None: raise ValueError('writer review assertion: proposed fixture context required')
    proposed_bytes=v.read(PROPOSED_REAL_REL)
    role_paths=[reviews[role].get('path') for role in REAL_REVIEW_ROLES]
    review_paths=rb.get('reviewPaths')
    if not isinstance(review_paths,list) or len(review_paths)!=4 or len(set(review_paths))!=4: raise ValueError('writer review assertion: reviewPaths must contain four distinct paths')
    if review_paths!=role_paths: raise ValueError('writer review assertion: reviewPaths ordered role-path equality')
    if len(set(role_paths))!=4: raise ValueError('writer review assertion: four distinct review documents required')
    expected_review_keys={'schema','status','verdict','review','synthetic','executable','design06Sha256','proposedManifestPath','proposedManifestSha256','sourceSetRootSha256','artifactSetRootSha256','routerAbiResolutionSha256','bindsFinalExecutionManifest','finalExecutionManifestSha256'}
    for role in REAL_REVIEW_ROLES:
        record=reviews[role]
        if record.get('status')!='PASS' or set(record)!={'path','status'}: raise ValueError('writer review assertion: manifest status/shape '+role)
        review_doc=review_doc_overrides.get(record['path'])
        if review_doc is None: review_doc=v.json(record['path'])
        if set(review_doc)!=expected_review_keys: raise ValueError('writer review assertion: document keys/forbidden forward binding '+role)
        if review_doc.get('schema')!='ensemblelp.ethereum-sepolia.review-binding.v5': raise ValueError('writer review assertion: document schema '+role)
        if review_doc.get('review')!=role: raise ValueError('writer review assertion: review role '+role)
        if review_doc.get('status')!='PASS': raise ValueError('writer review assertion: document status '+role)
        if review_doc.get('verdict')!='PASS': raise ValueError('writer review assertion: document verdict '+role)
        if review_doc.get('synthetic') is not True or review_doc.get('executable') is not False: raise ValueError('writer review assertion: fixture flags '+role)
        if review_doc.get('design06Sha256')!=sha(v.read(DESIGN_REL)): raise ValueError('writer review assertion: design binding '+role)
        if review_doc.get('routerAbiResolutionSha256')!='c4784a4bcc1621557f570ae92a49e925f7ab5a3d3ad2695f98405fd832a47db6': raise ValueError('writer review assertion: router binding '+role)
        if review_doc.get('proposedManifestPath')!=PROPOSED_REAL_REL or review_doc.get('proposedManifestSha256')!=sha(proposed_bytes): raise ValueError('writer review assertion: proposed binding '+role)
        if review_doc.get('sourceSetRootSha256')!=sources['executionRootHash'] or review_doc.get('artifactSetRootSha256')!=rb['executionArtifactSetRootSha256']: raise ValueError('writer review assertion: roots '+role)
        if review_doc.get('bindsFinalExecutionManifest') is not False or review_doc.get('finalExecutionManifestSha256') is not None: raise ValueError('writer review assertion: forbidden forward binding '+role)
    finalized=rb.get('finalizedFrom')
    if not finalized or finalized.get('proposedManifestPath')!=PROPOSED_REAL_REL or finalized.get('proposedManifestSha256')!=sha(proposed_bytes): raise ValueError('final execution binding assertion: finalizedFrom')
    bindings=rb.get('finalExecutionBindings')
    expected={'chainId':11155111,'executionSourceSetRootSha256':sources['executionRootHash'],'executionArtifactSetRootSha256':rb['executionArtifactSetRootSha256'],'routerAbiResolutionSha256':'c4784a4bcc1621557f570ae92a49e925f7ab5a3d3ad2695f98405fd832a47db6'}
    if bindings!=expected: raise ValueError('final execution binding assertion: fields')
    return True

def validate_manifest_complete(v,schema,doc,inventory,accepted,proposed_fixture=None,review_doc_overrides=None):
    cross_error=None
    try: crossfield_manifest(v,doc,inventory,accepted,proposed_fixture,review_doc_overrides)
    except Exception as exc: cross_error=type(exc).__name__+': '+str(exc)
    schema_errors=manifest_schema_errors(schema,doc)
    if cross_error or schema_errors:
        raise ValueError('cross-field='+str(cross_error)+'; schema='+'; '.join(schema_errors[:8]))
    return True

FREEZE_ALGORITHM={
    'memberRecord':'{"path":repo-relative-path,"sha256":lowercase-SHA256-exact-file-bytes}',
    'memberOrdering':'PATH_UTF8_BYTES_ASCENDING_UNIQUE',
    'rootInput':'CANONICAL_COMPACT_UTF8_JSON_MEMBER_ARRAY_ONLY_NO_LF_NO_SELF_NO_ROOT_FIELD',
    'root':'SHA256(rootInput)'
}

def expected_freeze_members(v):
    inventory=v.json(BASE_REL+'/source-inventory.json'); index=v.json(BASE_REL+'/workflow/fixture-index.json')
    paths={DESIGN_REL,EXAMPLE_REL,BASE_REL+'/manifest-schema.json',BASE_REL+'/source-inventory.json',BASE_REL+'/validate_design06.py',BASE_REL+'/synthetic-reveal-canaries.json',REPORT_REL,RERUN_REPORT_REL,ROUTER_REL,EVIDENCE_REL,ROUTER_FIXTURES_REL,ACCEPTED_REL,HOOK6_PRODUCTION_REL,BASE_REL+'/workflow/fixture-index.json'}
    paths.update(x['path'] for x in inventory['files'])
    paths.update(x['path'] for x in index['artifacts']); paths.update(x['path'] for x in index['inputs'])
    if FREEZE_REL in paths or FREEZE_REPORT_REL in paths: raise ValueError('freeze self/report membership')
    return [{'path':p,'sha256':sha(v.read(p))} for p in sorted(paths,key=lambda x:x.encode())]

def design_freeze_root(members): return sha(compact(members))

def verify_static_reports_for_freeze(v):
    first=v.read(REPORT_REL); second=v.read(RERUN_REPORT_REL)
    if first!=second: raise ValueError('static reports are not byte-identical')
    report=json.loads(first.decode(),object_pairs_hook=unique_pairs)
    if report['status']!='PASS' or report['checksFailed']!=0: raise ValueError('static report not PASS')
    for rel,expected in report['inputSha256'].items():
        if sha(v.read(rel))!=expected: raise ValueError('stale static report input: '+rel)
    return report

def verify_freeze_document(v,freeze,byte_overrides=None):
    byte_overrides=byte_overrides or {}
    expected_keys={'schema','status','synthetic','executable','algorithm','members','designFreezeRootSha256'}
    if set(freeze)!=expected_keys or freeze['schema']!='ensemblelp.ethereum-sepolia.design-freeze.v5' or freeze['status']!='DESIGN_FREEZE' or freeze['synthetic'] or freeze['executable']: raise ValueError('freeze record shape')
    if freeze['algorithm']!=FREEZE_ALGORITHM: raise ValueError('freeze algorithm')
    members=freeze['members']; paths=[m.get('path') for m in members]
    if any(set(m)!={'path','sha256'} for m in members): raise ValueError('freeze member record keys')
    if paths!=sorted(paths,key=lambda x:x.encode()) or len(paths)!=len(set(paths)): raise ValueError('freeze member ordering/uniqueness')
    expected=expected_freeze_members(v)
    if set(paths)!={m['path'] for m in expected}: raise ValueError('freeze member set omission or addition')
    if FREEZE_REL in paths or FREEZE_REPORT_REL in paths: raise ValueError('freeze self/report member')
    expected_hashes={m['path']:m['sha256'] for m in expected}
    for member in members:
        path=member['path']
        data=byte_overrides.get(path,v.read(path))
        if sha(data)!=member['sha256'] or member['sha256']!=expected_hashes[path]: raise ValueError('freeze member hash or byte mutation: '+path)
    root=design_freeze_root(members)
    if freeze['designFreezeRootSha256']!=root: raise ValueError('freeze root mismatch')
    if v.read(FREEZE_REL)!=canonical(freeze): raise ValueError('freeze record noncanonical bytes')
    for rel in [DESIGN_REL,REPORT_REL,RERUN_REPORT_REL]:
        if root.encode() in v.read(rel): raise ValueError('cyclic freeze root embedded in '+rel)
    verify_static_reports_for_freeze(v)
    return True

def write_freeze(v,args):
    try:
        verify_static_reports_for_freeze(v)
        members=expected_freeze_members(v)
        freeze={'schema':'ensemblelp.ethereum-sepolia.design-freeze.v5','status':'DESIGN_FREEZE','synthetic':False,'executable':False,'algorithm':FREEZE_ALGORITHM,'members':members,'designFreezeRootSha256':design_freeze_root(members)}
        target=Path(args.write_freeze)
        if not target.is_absolute(): target=v.root/target
        if target.relative_to(v.root).as_posix()!=FREEZE_REL: raise ValueError('freeze target must be '+FREEZE_REL)
        target.write_bytes(canonical(freeze))
        print(json.dumps({'status':'PASS','members':len(members),'designFreezeRootSha256':freeze['designFreezeRootSha256'],'freezeSha256':sha(target.read_bytes()),'path':FREEZE_REL},indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({'status':'FAIL','error':type(exc).__name__+': '+str(exc)},indent=2)); return 1

def freeze_main(v,args):
    try:
        freeze=v.json(FREEZE_REL)
        v.check('freeze-positive-complete-verification',lambda: verify_freeze_document(v,freeze))
        v.check('freeze-member-count',lambda: len(freeze['members'])==len(expected_freeze_members(v)))
        def omission():
            bad=copy.deepcopy(freeze); bad['members'].pop(0); verify_freeze_document(v,bad)
        v.expect_fail_reason('freeze-member-omission-negative',omission,'freeze member set')
        target=BASE_REL+'/workflow/inputs/source-a.txt'; original=v.read(target); mutated=bytes([original[0]^1])+original[1:]
        v.expect_fail_reason('freeze-member-byte-mutation-negative',lambda: verify_freeze_document(v,freeze,{target:mutated}),'freeze member hash or byte mutation')
        def hash_mutation():
            bad=copy.deepcopy(freeze); bad['members'][0]['sha256']='0'*64; verify_freeze_document(v,bad)
        v.expect_fail_reason('freeze-recorded-hash-mutation-negative',hash_mutation,'freeze member hash or byte mutation')
        def root_mutation():
            bad=copy.deepcopy(freeze); bad['designFreezeRootSha256']='0'*64; verify_freeze_document(v,bad)
        v.expect_fail_reason('freeze-root-mutation-negative',root_mutation,'freeze root mismatch')
        def self_member():
            bad=copy.deepcopy(freeze); bad['members'].append({'path':FREEZE_REL,'sha256':sha(v.read(FREEZE_REL))}); bad['members'].sort(key=lambda x:x['path'].encode()); verify_freeze_document(v,bad)
        v.expect_fail_reason('freeze-self-member-negative',self_member,'freeze member set')
        v.check('freeze-root-absent-from-static-reports',lambda: all(freeze['designFreezeRootSha256'].encode() not in v.read(rel) for rel in [DESIGN_REL,REPORT_REL,RERUN_REPORT_REL]))
        v.check('freeze-validation-report-not-member',lambda: FREEZE_REPORT_REL not in {m['path'] for m in freeze['members']})
    except Exception as exc:
        v.check('freeze-load',lambda: (_ for _ in ()).throw(exc))
    passed=sum(x['pass'] for x in v.results); failed=len(v.results)-passed
    report={'schema':'ensemblelp.ethereum-sepolia.design06-freeze-validation.v1','status':'PASS' if failed==0 else 'FAIL','scope':'REAL_DESIGN_FREEZE_ONLY_NO_FORGE_ANVIL_GIT_NETWORK_WALLET_SIGNING_BROADCAST','checksTotal':len(v.results),'checksPassed':passed,'checksFailed':failed,'checks':v.results,'freezePath':FREEZE_REL,'freezeSha256':sha(v.read(FREEZE_REL)) if (v.root/FREEZE_REL).is_file() else None,'designFreezeRootSha256':freeze.get('designFreezeRootSha256') if 'freeze' in locals() else None,'memberCount':len(freeze['members']) if 'freeze' in locals() else 0,'notFreezeMember':True}
    if args.write_freeze_report:
        target=Path(args.write_freeze_report)
        if not target.is_absolute(): target=v.root/target
        if target.relative_to(v.root).as_posix()!=FREEZE_REPORT_REL: raise ValueError('freeze report target must be '+FREEZE_REPORT_REL)
        target.write_bytes(canonical(report))
    print(json.dumps({'status':report['status'],'checksTotal':len(v.results),'checksPassed':passed,'checksFailed':failed,'report':args.write_freeze_report,'failures':[x for x in v.results if not x['pass']]},indent=2))
    return 0 if failed==0 else 1

def executable_gate(doc):
    if doc.get('synthetic') or not doc.get('executable',False): raise ValueError('synthetic/non-executable')

def main():
    parser=argparse.ArgumentParser()
    default_root=Path(__file__).resolve().parents[5]
    parser.add_argument('--root',default=str(default_root))
    parser.add_argument('--write-report')
    parser.add_argument('--write-freeze')
    parser.add_argument('--verify-freeze',action='store_true')
    parser.add_argument('--write-freeze-report')
    args=parser.parse_args()
    v=Validator(Path(args.root))
    if args.write_freeze: return write_freeze(v,args)
    if args.verify_freeze: return freeze_main(v,args)
    loaded={}
    json_paths=[BASE_REL+'/manifest-schema.json',EXAMPLE_REL,BASE_REL+'/source-inventory.json',BASE_REL+'/synthetic-reveal-canaries.json',BASE_REL+'/workflow/fixture-index.json',PROPOSED_REAL_REL,ACCEPTED_REAL_REL,ACCEPTED_REL,EVIDENCE_REL,ROUTER_FIXTURES_REL]
    for rel in json_paths:
        v.check('json-unique-'+rel,lambda rel=rel: loaded.setdefault(rel,v.json(rel)))
    if any(not x['pass'] for x in v.results):
        return finish(v,args,loaded)
    schema=loaded[BASE_REL+'/manifest-schema.json']; example=loaded[EXAMPLE_REL]; inventory=loaded[BASE_REL+'/source-inventory.json']; accepted=loaded[ACCEPTED_REL]; evidence=loaded[EVIDENCE_REL]; router_fixtures=loaded[ROUTER_FIXTURES_REL]; proposed_real=loaded[PROPOSED_REAL_REL]; accepted_real=loaded[ACCEPTED_REAL_REL]
    v.check('draft-2020-12-schema',lambda: jsonschema.Draft202012Validator.check_schema(schema))
    def schema_validation():
        errors=list(jsonschema.Draft202012Validator(schema,format_checker=jsonschema.FormatChecker()).iter_errors(example))
        if errors: raise ValueError('; '.join(e.json_path+': '+e.message for e in errors[:5]))
        return True
    v.check('example06-schema-rfc3339',schema_validation)
    v.check('example06-full-schema-cross-field',lambda: validate_manifest_complete(v,schema,example,inventory,accepted))
    v.check('real-shaped-proposed-full-schema-cross-field',lambda: validate_manifest_complete(v,schema,proposed_real,inventory,accepted))
    v.check('real-shaped-accepted-full-schema-cross-field',lambda: validate_manifest_complete(v,schema,accepted_real,inventory,accepted,proposed_real))
    v.check('real-shaped-fixtures-non-executable',lambda: all('SYNTHETIC NON-EXECUTABLE' in doc['limitations'][0] and not doc.get('executable',False) for doc in [proposed_real,accepted_real]))
    v.expect_fail('real-shaped-proposed-execution-negative',lambda: executable_gate(proposed_real))
    v.expect_fail('real-shaped-accepted-execution-negative',lambda: executable_gate(accepted_real))
    v.check('example06-status-revision',lambda: example['status']=='PROPOSED_EXAMPLE_NON_EXECUTABLE' and example['revision']==6)
    v.check('design06-example-binding',lambda: example['reviewBinding']['design06']['sha256']==sha(v.read(DESIGN_REL)))
    v.check('router-resolution-binding',lambda: example['universalRouter']['abiResolutionSha256']==sha(v.read(ROUTER_REL))=='c4784a4bcc1621557f570ae92a49e925f7ab5a3d3ad2695f98405fd832a47db6')
    v.check('router-evidence-manifest-binding',lambda: example['universalRouter']['evidenceManifestSha256']==sha(v.read(EVIDENCE_REL))=='527e5951c305b84ac669fdcf8439fb89fcc1eaddb14d5d2f8de25b0bee995cd4')
    v.check('router-fixtures-binding',lambda: example['universalRouter']['fixturesSha256']==sha(v.read(ROUTER_FIXTURES_REL)))

    # Existing inventory and accepted production baseline.
    files=inventory['files']; paths=[x['path'] for x in files]; mapping={x['path']:x['sha256'] for x in files}
    v.check('inventory-214-unique',lambda: len(files)==len(set(paths))==214 and paths==sorted(paths,key=lambda x:x.encode()))
    v.check('inventory-counts',lambda: inventory['counts']['existingTotal']==214 and inventory['counts']['executionTotal']==235 and inventory['counts']['importClosure']==128 and inventory['counts']['importRoots']==60)
    class_counts=collections.Counter(x['class'] for x in files)
    v.check('inventory-class-counts',lambda: dict(sorted(class_counts.items()))==inventory['counts']['byClass'])
    for entry in files:
        def file_check(entry=entry):
            data=v.read(entry['path'])
            return len(data)==entry['bytes'] and sha(data)==entry['sha256']
        v.check('source-file-'+entry['path'],file_check)
    v.check('existing-source-root',lambda: source_root(mapping)==inventory['existingRootHash']==example['sources']['existingRootHash'])
    v.check('inventory-hash-binding',lambda: example['sources']['inventorySha256']==sha(v.read(BASE_REL+'/source-inventory.json')))
    v.check('accepted47-manifest-hash',lambda: sha(v.read(ACCEPTED_REL))==inventory['acceptedProductionManifest']['sha256']=='3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be')
    v.check('accepted47-count',lambda: len(accepted['files'])==47)
    for p,h in accepted['files'].items(): v.check('accepted47-'+p,lambda p=p,h=h: sha(v.read(p))==h and mapping[p]==h)
    current_production={p.relative_to(v.root).as_posix() for p in (v.root/'protocol/src').rglob('*.sol')}
    current_scripts={p.relative_to(v.root).as_posix() for p in (v.root/'protocol/script').rglob('*.sol')}
    current_tests={p.relative_to(v.root).as_posix() for p in (v.root/'protocol/test').rglob('*.sol')}
    v.check('all-21-production',lambda: {p for p in paths if p.startswith('protocol/src/')}==current_production and len(current_production)==21)
    v.check('all-existing-scripts',lambda: {p for p in paths if p.startswith('protocol/script/')}==current_scripts and len(current_scripts)==2)
    v.check('all-existing-tests',lambda: {p for p in paths if p.startswith('protocol/test/')}==current_tests and len(current_tests)==37)
    for p in OMITTED_PRODUCTION:
        v.check('omitted-production-present-'+p,lambda p=p: p in mapping)
        v.check('omitted-production-negative-'+p,lambda p=p: source_root({k:h for k,h in mapping.items() if k!=p})!=inventory['existingRootHash'])
    v.check('unknown-source-addition-negative',lambda: source_root({**mapping,'synthetic/unknown.sol':'0'*64})!=inventory['existingRootHash'])
    v.check('source-hash-mutation-negative',lambda: source_root({**mapping,OMITTED_PRODUCTION[0]:'0'*64})!=inventory['existingRootHash'])

    # Recompute import closure from all current first-party Solidity roots.
    remaps=inventory['remappings']; import_roots=current_production|current_scripts|current_tests
    def derive_closure():
        seen=set(); stack=[v.root/p for p in sorted(import_roots)]
        while stack:
            path=stack.pop(); rel=path.relative_to(v.root).as_posix()
            if rel in seen: continue
            v.path(rel); seen.add(rel)
            for spec in imports(path): stack.append(v.root/resolve_import(v,path,spec,remaps))
        return seen
    closure=set()
    def closure_check():
        nonlocal closure
        closure=derive_closure()
        declared={x['path'] for x in files if x['importClosure']}
        return closure==declared and len(closure)==128
    v.check('import-closure-128-exact',closure_check)
    for tier,prefix,count in [('v4-core','protocol/lib/v4-core/src/',45),('forge-std','protocol/lib/forge-std/src/',20),('solmate','protocol/lib/v4-core/lib/solmate/',3)]:
        v.check('external-tier-'+tier,lambda prefix=prefix,count=count: len({p for p in closure if p.startswith(prefix)})==count)
        v.check('external-tier-omission-negative-'+tier,lambda prefix=prefix: source_root({k:h for k,h in mapping.items() if not k.startswith(prefix)})!=inventory['existingRootHash'])
    for p in ['protocol/lib/v4-core/lib/solmate/src/test/utils/mocks/MockERC20.sol','protocol/lib/v4-core/lib/solmate/src/tokens/ERC20.sol','protocol/lib/v4-core/lib/solmate/src/auth/Owned.sol']:
        v.check('solmate-token-import-'+p,lambda p=p: p in closure)
    v.check('openzeppelin-empty-current-tier',lambda: not any(p.startswith('protocol/lib/v4-core/lib/openzeppelin-contracts/') for p in closure))
    for item in evidence['files']:
        v.check('router-evidence-file-'+item['path'],lambda item=item: len(v.read(item['path']))==item['bytes'] and sha(v.read(item['path']))==item['sha256'])
    v.check('router-evidence-58',lambda: len(evidence['files'])==58)

    pending=inventory['pendingWriterFiles']; pending_paths=[x['path'] for x in pending]
    expected_pending=sorted(WRITER_A+WRITER_B)
    expected_pending_records=[{'owner':'WriterA' if p in WRITER_A else 'WriterB','path':p,'sha256':None,'status':'PENDING_WRITER_IMPLEMENTATION'} for p in expected_pending]
    v.check('pending-21-exact-disjoint',lambda: pending_paths==expected_pending and len(set(WRITER_A)&set(WRITER_B))==0 and len(pending_paths)==21)
    v.check('pending-inventory-ordered-path-owner',lambda: pending==expected_pending_records)
    v.check('pending-example-ordered-path-owner',lambda: example['sources']['pendingWriterFiles']==expected_pending_records)
    v.check('pending-null-not-computed',lambda: all(x['sha256'] is None and x['status']=='PENDING_WRITER_IMPLEMENTATION' for x in pending))
    v.check('pending-currently-absent',lambda: all(not (v.root/p).exists() for p in pending_paths))
    v.check('pending-writer-root',lambda: pending_root(pending_paths)==inventory['pendingWriterFilesRootSha256']==example['sources']['pendingWriterFilesRootSha256'])
    v.check('execution-root-pending',lambda: inventory['executionRootHash'] is None and example['sources']['executionRootHash'] is None)
    omitted_accepted_path=sorted(accepted['files'])[0]
    def accepted_omission():
        bad_inventory=copy.deepcopy(inventory)
        bad_inventory['files']=[x for x in bad_inventory['files'] if x['path']!=omitted_accepted_path]
        validate_manifest_complete(v,schema,proposed_real,bad_inventory,accepted)
    v.expect_fail_reason('accepted47-omission-full-path-negative',accepted_omission,'accepted-47 omission: '+omitted_accepted_path)
    def pending_root_mutation():
        bad=copy.deepcopy(example); bad['sources']['executionRootHash']='1'*64
        validate_manifest_complete(v,schema,bad,inventory,accepted)
    v.expect_fail_reason('non-null-execution-root-with-pending-writers-negative',pending_root_mutation,'pending execution root assertion')
    def refresh_mutated_pending_root(bad):
        bad['sources']['pendingWriterFilesRootSha256']=pending_root([x['path'] for x in bad['sources']['pendingWriterFiles']])
    def pending_path_replacement():
        bad=copy.deepcopy(example); bad['sources']['pendingWriterFiles'][0]['path']='synthetic/not-a-writer.txt'; refresh_mutated_pending_root(bad)
        validate_manifest_complete(v,schema,bad,inventory,accepted)
    v.expect_fail_reason('pending-writer-path-replacement-full-path-negative',pending_path_replacement,'pending writer ordered path/owner assertion')
    def pending_path_duplication():
        bad=copy.deepcopy(example); bad['sources']['pendingWriterFiles'][1]=copy.deepcopy(bad['sources']['pendingWriterFiles'][0]); refresh_mutated_pending_root(bad)
        validate_manifest_complete(v,schema,bad,inventory,accepted)
    v.expect_fail_reason('pending-writer-path-duplication-full-path-negative',pending_path_duplication,'pending writer path uniqueness assertion')
    def pending_owner_mutation():
        bad=copy.deepcopy(example); bad['sources']['pendingWriterFiles'][0]['owner']='WriterA'
        validate_manifest_complete(v,schema,bad,inventory,accepted)
    v.expect_fail_reason('pending-writer-owner-mutation-full-path-negative',pending_owner_mutation,'pending writer ordered path/owner assertion')
    def pending_list_root_mismatch():
        bad=copy.deepcopy(example); bad['sources']['pendingWriterFilesRootSha256']='0'*64
        validate_manifest_complete(v,schema,bad,inventory,accepted)
    v.expect_fail_reason('pending-writer-root-mismatch-full-path-negative',pending_list_root_mismatch,'pending writer root assertion: example list mismatch')
    def missing_writer_at_proposed():
        bad=copy.deepcopy(proposed_real); del bad['sources']['writerFiles'][sorted(bad['sources']['writerFiles'])[0]]
        validate_manifest_complete(v,schema,bad,inventory,accepted)
    v.expect_fail_reason('missing-writer-full-path-negative',missing_writer_at_proposed,'writer implementation assertion: exactly 21 required')
    def pending_writers_at_proposed():
        bad=copy.deepcopy(proposed_real)
        for record in bad['sources']['writerFiles'].values():
            record['sha256']=None; record['status']='PENDING_WRITER_IMPLEMENTATION'
        validate_manifest_complete(v,schema,bad,inventory,accepted)
    v.expect_fail_reason('pending-writer-at-otherwise-valid-proposed-freeze-negative',pending_writers_at_proposed,'writer implementation assertion: pending writer')
    def proposed_root_null():
        bad=copy.deepcopy(proposed_real); bad['sources']['executionRootHash']=None
        validate_manifest_complete(v,schema,bad,inventory,accepted)
    v.expect_fail_reason('proposed-null-execution-root-negative',proposed_root_null,'execution source root assertion')
    def proposed_artifact_pending():
        bad=copy.deepcopy(proposed_real); bad['artifacts']['EnsembleRouter']['execution']['status']='PENDING_IMPLEMENTATION_BUILD'
        validate_manifest_complete(v,schema,bad,inventory,accepted)
    v.expect_fail_reason('proposed-pending-current-artifact-negative',proposed_artifact_pending,'current artifact assertion')
    def proposed_design_pending():
        bad=copy.deepcopy(proposed_real); bad['reviewBinding']['designReview']['status']='PENDING_DESIGN_REVIEW'
        validate_manifest_complete(v,schema,bad,inventory,accepted)
    v.expect_fail_reason('proposed-pending-design-review-negative',proposed_design_pending,'design review assertion')
    def proposed_hook6_pending():
        bad=copy.deepcopy(proposed_real); bad['reviewBinding']['hook6Acceptance']['status']='PENDING_FINAL_INTEGRATED_ACCEPTANCE'
        validate_manifest_complete(v,schema,bad,inventory,accepted)
    v.expect_fail_reason('proposed-pending-hook6-negative',proposed_hook6_pending,'hook6 acceptance assertion')
    def accepted_review_omission():
        bad=copy.deepcopy(accepted_real); del bad['reviewBinding']['writerReviews']['runnerSpec']
        validate_manifest_complete(v,schema,bad,inventory,accepted,proposed_real)
    v.expect_fail_reason('accepted-writer-review-omission-negative',accepted_review_omission,'writer review assertion')
    def accepted_manifest_review_status_fail():
        bad=copy.deepcopy(accepted_real); bad['reviewBinding']['writerReviews']['runnerSpec']['status']='FAIL'
        validate_manifest_complete(v,schema,bad,inventory,accepted,proposed_real)
    v.expect_fail_reason('accepted-writer-review-status-FAIL-full-path-negative',accepted_manifest_review_status_fail,'writer review assertion: manifest status/shape runnerSpec')
    def accepted_review_doc_mutation(role,mutator):
        path=accepted_real['reviewBinding']['writerReviews'][role]['path']; doc=v.json(path); mutator(doc)
        validate_manifest_complete(v,schema,accepted_real,inventory,accepted,proposed_real,{path:doc})
    v.expect_fail_reason('accepted-writer-review-document-status-FAIL-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('status','FAIL')),'writer review assertion: document status runnerSpec')
    v.expect_fail_reason('accepted-writer-review-verdict-FAIL-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('verdict','FAIL')),'writer review assertion: document verdict runnerSpec')
    v.expect_fail_reason('accepted-writer-review-wrong-review-field-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('review','runnerQuality')),'writer review assertion: review role runnerSpec')
    v.expect_fail_reason('accepted-writer-review-wrong-schema-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('schema','ensemblelp.ethereum-sepolia.review-binding.v4')),'writer review assertion: document schema runnerSpec')
    v.expect_fail_reason('accepted-writer-review-design-binding-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('design06Sha256','0'*64)),'writer review assertion: design binding runnerSpec')
    v.expect_fail_reason('accepted-writer-review-router-binding-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('routerAbiResolutionSha256','0'*64)),'writer review assertion: router binding runnerSpec')
    v.expect_fail_reason('accepted-writer-review-proposed-binding-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('proposedManifestSha256','0'*64)),'writer review assertion: proposed binding runnerSpec')
    v.expect_fail_reason('accepted-writer-review-source-root-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('sourceSetRootSha256','0'*64)),'writer review assertion: roots runnerSpec')
    v.expect_fail_reason('accepted-writer-review-artifact-root-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('artifactSetRootSha256','0'*64)),'writer review assertion: roots runnerSpec')
    v.expect_fail_reason('accepted-writer-review-forward-flag-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('bindsFinalExecutionManifest',True)),'writer review assertion: forbidden forward binding runnerSpec')
    v.expect_fail_reason('accepted-writer-review-forward-hash-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('finalExecutionManifestSha256','0'*64)),'writer review assertion: forbidden forward binding runnerSpec')
    v.expect_fail_reason('accepted-writer-review-extra-ledger-forward-key-full-path-negative',lambda: accepted_review_doc_mutation('runnerSpec',lambda d: d.__setitem__('acceptanceLedgerSha256','0'*64)),'writer review assertion: document keys/forbidden forward binding runnerSpec')
    def accepted_duplicate_review_paths():
        bad=copy.deepcopy(accepted_real); rb=bad['reviewBinding']; path=rb['writerReviews']['runnerSpec']['path']
        for role in REAL_REVIEW_ROLES: rb['writerReviews'][role]['path']=path
        rb['reviewPaths']=[path]*4
        validate_manifest_complete(v,schema,bad,inventory,accepted,proposed_real)
    v.expect_fail_reason('accepted-writer-review-duplicate-path-full-path-negative',accepted_duplicate_review_paths,'writer review assertion: reviewPaths must contain four distinct paths')
    def accepted_swapped_review_roles():
        bad=copy.deepcopy(accepted_real); rb=bad['reviewBinding']
        rb['writerReviews']['runnerSpec']['path'],rb['writerReviews']['runnerQuality']['path']=rb['writerReviews']['runnerQuality']['path'],rb['writerReviews']['runnerSpec']['path']
        rb['reviewPaths'][0],rb['reviewPaths'][1]=rb['reviewPaths'][1],rb['reviewPaths'][0]
        validate_manifest_complete(v,schema,bad,inventory,accepted,proposed_real)
    v.expect_fail_reason('accepted-writer-review-swapped-role-full-path-negative',accepted_swapped_review_roles,'writer review assertion: review role runnerSpec')
    def accepted_review_paths_reordered():
        bad=copy.deepcopy(accepted_real); bad['reviewBinding']['reviewPaths'][0],bad['reviewBinding']['reviewPaths'][1]=bad['reviewBinding']['reviewPaths'][1],bad['reviewBinding']['reviewPaths'][0]
        validate_manifest_complete(v,schema,bad,inventory,accepted,proposed_real)
    v.expect_fail_reason('accepted-reviewPaths-ordered-equality-full-path-negative',accepted_review_paths_reordered,'writer review assertion: reviewPaths ordered role-path equality')
    def accepted_final_binding_omission():
        bad=copy.deepcopy(accepted_real); bad['reviewBinding']['finalizedFrom']=None
        validate_manifest_complete(v,schema,bad,inventory,accepted,proposed_real)
    v.expect_fail_reason('accepted-final-binding-omission-negative',accepted_final_binding_omission,'final execution binding assertion')
    def accepted_final_proposed_hash_mutation():
        bad=copy.deepcopy(accepted_real); bad['reviewBinding']['finalizedFrom']['proposedManifestSha256']='0'*64
        validate_manifest_complete(v,schema,bad,inventory,accepted,proposed_real)
    v.expect_fail_reason('accepted-final-binding-value-mutation-full-path-negative',accepted_final_proposed_hash_mutation,'final execution binding assertion: finalizedFrom')
    def accepted_final_chain_id_mutation():
        bad=copy.deepcopy(accepted_real); bad['reviewBinding']['finalExecutionBindings']['chainId']=11155112
        validate_manifest_complete(v,schema,bad,inventory,accepted,proposed_real)
    v.expect_fail_reason('accepted-final-chain-id-value-mutation-full-path-negative',accepted_final_chain_id_mutation,'final execution binding assertion: fields')
    def unknown_execution():
        actual=set(pending_paths)|set(paths)|{'synthetic/unknown.sol'}
        if actual!=set(pending_paths)|set(paths): raise ValueError('unknown addition')
    v.expect_fail('unknown-execution-addition-negative',unknown_execution)

    # Retained artifacts and pending current builds.
    expected_artifacts={'ForecastValidation','FiveRangeAllocationExecution','DirectExitExecution','DirectExitLegacy','DirectExitEvidenceLib','DirectExitComparatorMath','TokenA','TokenB','EnsembleRouter','EnsembleScoring','EnsembleHook','EnsembleVault'}
    v.check('exact-12-artifacts',lambda: set(example['artifacts'])==expected_artifacts==set(example['deployments']))
    artifact_docs={}
    for name,record in example['artifacts'].items():
        retained=record['retained']; execution=record['execution']
        def artifact_check(name=name,retained=retained):
            data=v.read(retained['path']); doc=json.loads(data.decode(),object_pairs_hook=unique_pairs); artifact_docs[name]=doc
            return sha(data)==retained['sha256'] and sha(compact(doc['abi']))==retained['abiSha256'] and sha(zero_template(doc['bytecode']))==retained['creationTemplateSha256'] and sha(zero_template(doc['deployedBytecode']))==retained['runtimeTemplateSha256'] and retained['provenance']=='RETAINED_DEMO_ARTIFACT_NONCURRENT_BUILD'
        v.check('retained-artifact-'+name,artifact_check)
        v.check('retained-artifact-path-'+name,lambda name=name,retained=retained: retained['path']==f'demo/vault/artifacts/{name}.json')
        v.check('pending-execution-artifact-'+name,lambda execution=execution: execution['status']=='PENDING_IMPLEMENTATION_BUILD' and all(execution[k] is None for k in ['sha256','abiSha256','creationTemplateSha256','runtimeTemplateSha256']))
    v.check('correct-token-artifacts',lambda: example['artifacts']['TokenA']['retained']['path']=='demo/vault/artifacts/TokenA.json' and example['artifacts']['TokenB']['retained']['path']=='demo/vault/artifacts/TokenB.json' and example['artifacts']['TokenA']['retained']['sha256']==example['artifacts']['TokenB']['retained']['sha256']=='8d61b0f0200447a3501414e79ce59f6d8547455118c649755d936a09785e555c')
    v.check('retained-artifact-root',lambda: artifact_root(example['artifacts'],'retained')==example['reviewBinding']['retainedArtifactSetRootSha256'])
    v.check('execution-artifact-root-pending',lambda: example['reviewBinding']['executionArtifactSetRootSha256'] is None)
    v.check('hook6-acceptance-pending-not-fake',lambda: example['reviewBinding']['hook6Acceptance']['sha256'] is None and example['reviewBinding']['hook6Acceptance']['status']=='PENDING_FINAL_INTEGRATED_ACCEPTANCE')
    v.check('design-review-pending-not-fake',lambda: example['reviewBinding']['designReview']['sha256'] is None and example['reviewBinding']['designReview']['status']=='PENDING_DESIGN_REVIEW')

    # Exact 39-stage graph, calldata, deployments, and typed references.
    stages=example['stages']; by_id={s['id']:s for s in stages}
    v.check('39-stage-exact-graph',lambda: len(stages)==39 and [(s['id'],s['operation'],s['senderRole']) for s in stages]==EXPECTED_STAGES and all(s['dependsOn']==([] if i==0 else [stages[i-1]['id']]) for i,s in enumerate(stages)))
    deployer=[s for s in stages if s['senderRole']=='deployer']
    v.check('deployer-nonces-1000-1034',lambda: [int(s['nonce']) for s in deployer]==list(range(1000,1035)))
    v.check('curator-nonces',lambda: by_id['S26.commitA']['nonce']=='0' and by_id['S27.commitB']['nonce']=='0' and by_id['S29.revealA']['nonce']=='1' and by_id['S30.revealB']['nonce']=='1')
    v.check('stage-senders-zero-value',lambda: all(s['from'].lower()==example['signers'][s['senderRole']]['address'].lower() and s['value']=='0' for s in stages))
    public=[s for s in stages if s['expectedCalldata']['encoding']=='hex']; private=[s for s in stages if s['expectedCalldata']['encoding']=='private-domain-hash']
    v.check('37-public-2-private',lambda: len(public)==37 and [s['id'] for s in private]==['S29.revealA','S30.revealB'])
    for s in public:
        data=hexbytes(s['expectedCalldata']['data'])
        v.check('calldata-sha-'+s['id'],lambda s=s,data=data: sha(data)==s['expectedCalldata']['sha256'])
        v.check('calldata-keccak-'+s['id'],lambda s=s,data=data: '0x'+keccak(data).hex()==s['expectedCalldata']['keccak256'])
    for s in private:
        v.check('private-reveal-shape-'+s['id'],lambda s=s: 'data' not in s['expectedCalldata'] and s['expectedCalldata']['domain']=='ensemblelp.ethereum-sepolia.reveal-calldata.v1' and set(s['expectedCalldata'])=={'encoding','domain','sha256','keccak256'})

    deployments=example['deployments']; creation_by_name={}
    for s in stages:
        if not s['operation'].startswith('deploy-'): continue
        name=s['typedOperation']['artifact']; artifact=artifact_docs[name]; deployment=deployments[name]
        def deployment_check(s=s,name=name,artifact=artifact,deployment=deployment):
            creation=linked_creation(artifact,deployments)+constructor_args(artifact,s['typedOperation']['constructorArgs'])
            creation_by_name[name]=creation
            expected=hexbytes(deployment['salt']) if False else None
            if s['typedOperation']['kind']=='CREATE2_FACTORY': expected=hexbytes(s['typedOperation']['salt'])+creation
            else: expected=creation
            if expected!=hexbytes(s['expectedCalldata']['data']): raise ValueError('deployment calldata mismatch')
            if sha(creation)!=deployment['creationInputSha256']: raise ValueError('creation input hash')
            if deployment['kind']=='CREATE':
                address='0x'+keccak(rlp([hexbytes(s['from']),int(s['nonce'])]))[-20:].hex()
            else:
                address='0x'+keccak(b'\xff'+hexbytes(s['typedOperation']['factory'])+hexbytes(s['typedOperation']['salt'])+keccak(creation))[-20:].hex()
            return address.lower()==deployment['address'].lower()
        v.check('deployment-reencode-'+s['id'],deployment_check)
    v.check('hook-initcode-address-flags',lambda: '0x'+keccak(creation_by_name['EnsembleHook']).hex()==example['hook']['initCodeHash'] and int(example['hook']['predictedAddress'],16)&16383==64 and example['hook']['afterSwapFlag']==64)

    address_artifact={d['address'].lower():name for name,d in deployments.items()}
    def stage_args(s):
        op=s['typedOperation']
        if 'requestRef' in op and 'planRef' in op: return [dotted(example,op['requestRef']),dotted(example,op['planRef'])]
        if 'requestRef' in op: return [dotted(example,op['requestRef'])]
        if 'rowsRef' in op: return [op['epoch'],dotted(example,op['rowsRef']),op['minToken0Out'],op['minToken1Out']]
        return op['args']
    for s in stages:
        if s['operation'].startswith('deploy-') or s['operation']=='reveal': continue
        def call_check(s=s):
            if s['operation']=='swap':
                data=swap_calldata(example['pool'],deployments['EnsembleHook']['address'],s['typedOperation'])
                if s['typedOperation']['recipient'].lower()!=s['from'].lower(): raise ValueError('recipient is not original caller')
            else:
                artifact_name=address_artifact.get(s['to'].lower())
                artifact=artifact_docs[artifact_name] if artifact_name else None
                data=function_calldata(s['typedOperation']['signature'],stage_args(s),artifact)
            return data==hexbytes(s['expectedCalldata']['data'])
        v.check('function-reencode-'+s['id'],call_check)

    # Whole allocation and position hashes use the same ABI tuple rules as the calls.
    router_abi=artifact_docs['EnsembleRouter']
    apply_fn=[x for x in router_abi['abi'] if x.get('type')=='function' and x.get('name')=='applyFiveRangeAllocation'][0]
    request_item,plan_item=apply_fn['inputs']
    request=example['lifecycle']['allocationRequest']; plan=example['lifecycle']['allocationPlan']
    v.check('whole-request-hash',lambda: '0x'+keccak(abi_encode([abi_type(request_item)],[normalize_abi(request,request_item)])).hex()==example['lifecycle']['wholeRequestHash'])
    v.check('whole-plan-hash',lambda: '0x'+keccak(abi_encode([abi_type(plan_item)],[normalize_abi(plan,plan_item)])).hex()==example['lifecycle']['wholePlanHash'])
    position_type='(bytes32,int24,int24,uint128)[]'
    def rows_value(rows): return [(hexbytes(x['salt']),x['lower'],x['upper'],int(x['liquidity'])) for x in rows]
    def rows_hash(rows): return '0x'+keccak(abi_encode(['uint256','bytes32','address',position_type],[11155111,hexbytes(example['pool']['poolId']),deployments['EnsembleRouter']['address'],rows_value(rows)])).hex()
    v.check('current-rows-and-hash',lambda: example['lifecycle']['currentRows']==[x['position'] for x in plan['legs']] and rows_hash(example['lifecycle']['currentRows'])==example['lifecycle']['currentRowsHash'])
    v.check('residual-rows-and-hash',lambda: example['lifecycle']['removeFiveRange']['rows']==example['lifecycle']['partialExit']['residualRows'] and rows_hash(example['lifecycle']['partialExit']['residualRows'])==example['lifecycle']['partialExit']['residualRowsHash'])
    for label in ['partialExit','fullExit']:
        oracle=example['lifecycle'][label]['independentOracle']
        v.check('exit-oracle-'+label,lambda oracle=oracle: all(int(oracle['expectedPayout'+str(i)])==int(oracle['reductionPrincipal'+str(i)])+int(oracle['cashClaimPay'+str(i)]) and int(oracle['minToken'+str(i)+'Out'])==int(oracle['expectedPayout'+str(i)])*99//100>0 for i in [0,1]))
    removal=example['lifecycle']['removeFiveRange']['independentOracle']
    v.check('removal-oracle',lambda: all(int(removal['minToken'+str(i)+'Out'])==int(removal['taken'+str(i)])*99//100>0 for i in [0,1]) and removal['zeroLiquidity'])
    config=example['lifecycle']['config']
    v.check('900-second-relation',lambda: config['observationDuration']==900 and config['fixedCloseCap']>=config['activationDeadline']+900 and config['fixedCloseCap']-config['activationDeadline']==900)
    v.check('forecast-sums-and-aggregate',lambda: all(sum(map(int,example['lifecycle'][x]['qWad']))==10**18 for x in ['forecastA','forecastB']) and request['qWad']==[str((int(a)+int(b))//2) for a,b in zip(example['lifecycle']['forecastA']['qWad'],example['lifecycle']['forecastB']['qWad'])])
    v.check('s25-zero-placeholder',lambda: example['lifecycle']['openingReferenceTickPlaceholder']==0 and by_id['S25.openEpoch']['typedOperation']['args'][1]=='0')

    # Router positive and negative exact-calldata fixtures.
    v.check('router-five-field-policy',lambda: router_fixtures['exactInputSingleType']=='((address,address,uint24,int24,address),bool,uint128,uint128,bytes)' and router_fixtures['minHopPriceX36'] is None and example['universalRouter']['minHopPriceX36'] is None)
    positives=[x for x in router_fixtures['fixtures'] if x['acceptedByFrozenPolicy']]
    negatives=[x for x in router_fixtures['fixtures'] if not x['acceptedByFrozenPolicy']]
    v.check('router-two-positive-five-negative',lambda: len(positives)==2 and len(negatives)==5)
    for i,fixture in enumerate(positives):
        v.check('router-positive-reencode-'+fixture['name'],lambda fixture=fixture,i=i: router_fixture_calldata(router_fixtures['fixtureValues'],i==0)==hexbytes(fixture['calldata']) and sha(hexbytes(fixture['calldata']))==fixture['calldataSha256'] and '0x'+keccak(hexbytes(fixture['calldata'])).hex()==fixture['calldataKeccak256'])
    positive_bytes={x['calldata'] for x in positives}
    for fixture in negatives: v.check('router-negative-'+fixture['name'],lambda fixture=fixture: fixture['calldata'] not in positive_bytes)

    # Synthetic reveal canaries must not leak into public example/workflow records.
    canary_doc=loaded[BASE_REL+'/synthetic-reveal-canaries.json']
    public_bytes=v.read(EXAMPLE_REL)+b''.join(p.read_bytes() for p in (v.base/'workflow').rglob('*.json'))
    for canary in canary_doc['canaries']:
        v.check('synthetic-canary-absence-'+canary['label'],lambda canary=canary: canary['salt'][2:].encode() not in public_bytes and canary['rawCalldata'][2:].encode() not in public_bytes)

    # Full synthetic one-way workflow and negative mutations.
    index=loaded[BASE_REL+'/workflow/fixture-index.json']
    workflow={}
    for item in index['artifacts']:
        role=item['role']; rel=item['path']
        v.check('workflow-hash-'+role,lambda rel=rel,item=item: sha(v.read(rel))==item['sha256'])
        v.check('workflow-json-'+role,lambda rel=rel,role=role: workflow.setdefault(role,v.json(rel)))
    for item in index['inputs']: v.check('workflow-input-'+item['path'],lambda item=item: sha(v.read(item['path']))==item['sha256'])
    if all(x['pass'] for x in v.results if x['name'].startswith('workflow-')):
        freeze=workflow['design-freeze-constructibility']; design_review=workflow['design-review']; proposed=workflow['proposed-manifest']; final=workflow['final-execution-manifest']; ledger=workflow['execution-acceptance-ledger']
        freeze_bytes=v.read(BASE_REL+'/workflow/design-freeze-constructibility.json'); design_review_bytes=v.read(BASE_REL+'/workflow/design-review.json'); proposed_bytes=v.read(BASE_REL+'/workflow/proposed-manifest.json'); final_bytes=v.read(BASE_REL+'/workflow/final-execution-manifest.json')
        review_roles=['design','runnerSpec','runnerQuality','soliditySpec','solidityQuality']
        review_bytes={role:v.read(BASE_REL+'/workflow/'+('design-review.json' if role=='design' else role+'.json')) for role in review_roles}
        toy_source_map={item['path']:item['sha256'] for item in index['inputs'] if item['path'].endswith(('source-a.txt','source-b.txt'))}
        toy_source_root=source_root(toy_source_map)
        toy_artifact_item=[item for item in index['inputs'] if item['path'].endswith('artifact-a.json')][0]
        toy_artifact={'path':toy_artifact_item['path'],'sha256':toy_artifact_item['sha256'],'abiSha256':sha(b'[]'),'creationTemplateSha256':sha(b'\x00'),'runtimeTemplateSha256':sha(b'\x01')}
        toy_artifact_root=sha(compact({'ToyArtifact':toy_artifact}))
        v.check('workflow-design-review-construct',lambda: validate_design_review(design_review,freeze,freeze_bytes))
        v.check('workflow-proposed-construct',lambda: validate_proposed(proposed,design_review_bytes,toy_source_root,toy_artifact_root))
        for role in review_roles[1:]: v.check('workflow-writer-review-'+role,lambda role=role: validate_writer_review(workflow[role],proposed_bytes,toy_source_root,toy_artifact_root))
        v.check('workflow-final-construct',lambda: validate_final(final,proposed_bytes))
        v.check('workflow-ledger-join',lambda: validate_ledger(ledger,proposed_bytes,final_bytes,review_bytes))
        v.check('workflow-transition-order',lambda: index['transitions']==['DESIGN_FREEZE','DESIGN_REVIEW_PASS','WRITER_IMPLEMENTATION','PROPOSED_FREEZE','RUNNER_SPEC_REVIEW_PASS','RUNNER_QUALITY_REVIEW_PASS','SOLIDITY_SPEC_REVIEW_PASS','SOLIDITY_QUALITY_REVIEW_PASS','ACCEPTED_FOR_EXECUTION'])
        def dispatch(state):
            if state!='DESIGN_REVIEW_PASS': raise ValueError('writers blocked')
        v.check('workflow-writer-dispatch-after-design-pass',lambda: dispatch('DESIGN_REVIEW_PASS'))
        v.expect_fail('workflow-writer-dispatch-before-design-pass-negative',lambda: dispatch('DESIGN_FREEZE'))
        for role in review_roles[1:]:
            for field in ['proposedManifestSha256','sourceSetRootSha256','artifactSetRootSha256']:
                def mutation(role=role,field=field):
                    doc=copy.deepcopy(workflow[role]); doc[field]='0'*64
                    validate_writer_review(doc,proposed_bytes,toy_source_root,toy_artifact_root)
                v.expect_fail('workflow-'+role+'-'+field+'-negative',mutation)
        def final_mutation():
            doc=copy.deepcopy(final); doc['runnerSpecReviewSha256']=sha(review_bytes['runnerSpec']); validate_final(doc,proposed_bytes)
        v.expect_fail('workflow-final-review-hash-negative',final_mutation)
        def ledger_final_mutation():
            doc=copy.deepcopy(ledger); doc['finalExecutionManifestSha256']='0'*64; validate_ledger(doc,proposed_bytes,final_bytes,review_bytes)
        v.expect_fail('workflow-ledger-final-hash-negative',ledger_final_mutation)
        def ledger_review_mutation():
            doc=copy.deepcopy(ledger); doc['reviews']['design']['sha256']='0'*64; validate_ledger(doc,proposed_bytes,final_bytes,review_bytes)
        v.expect_fail('workflow-ledger-review-hash-negative',ledger_review_mutation)
        def self_hash_mutation():
            doc=copy.deepcopy(proposed); doc['manifestSha256']=sha(proposed_bytes); validate_proposed(doc,design_review_bytes,toy_source_root,toy_artifact_root)
        v.expect_fail('workflow-self-hash-negative',self_hash_mutation)
        v.expect_fail('workflow-synthetic-execution-negative',lambda: executable_gate(final))
    return finish(v,args,loaded)

def finish(v,args,loaded):
    names=[x['name'] for x in v.results]
    if len(names)!=len(set(names)):
        v.results.append({'name':'unique-check-labels','pass':False,'error':'duplicate labels'})
    else:
        v.results.append({'name':'unique-check-labels','pass':True})
    passed=sum(x['pass'] for x in v.results); failed=len(v.results)-passed
    inputs={}
    for rel in [DESIGN_REL,EXAMPLE_REL,BASE_REL+'/manifest-schema.json',BASE_REL+'/source-inventory.json',BASE_REL+'/validate_design06.py',BASE_REL+'/synthetic-reveal-canaries.json',BASE_REL+'/workflow/fixture-index.json',PROPOSED_REAL_REL,ACCEPTED_REAL_REL,ROUTER_REL,EVIDENCE_REL,ROUTER_FIXTURES_REL,ACCEPTED_REL,HOOK6_PRODUCTION_REL]:
        try: inputs[rel]=sha(v.read(rel))
        except Exception as exc: inputs[rel]='ERROR: '+str(exc)
    report={
        'schema':'ensemblelp.ethereum-sepolia.design06-static-validation.v1','status':'PASS' if failed==0 else 'FAIL',
        'scope':'STATIC_DESIGN_FIXTURE_ONLY_NO_FORGE_ANVIL_GIT_NETWORK_WALLET_SIGNING_BROADCAST',
        'command':'python3 '+BASE_REL+'/validate_design06.py --write-report '+BASE_REL+'/validation-report.json',
        'checksTotal':len(v.results),'checksPassed':passed,'checksFailed':failed,'checks':v.results,'inputSha256':inputs,
        'actualCounts':{'acceptedProductionBaseline':47,'existingInputs':214,'importRoots':60,'importClosure':128,'production':21,'existingScripts':2,'existingTests':37,'v4Core':45,'forgeStd':20,'solmate':3,'pendingWriters':21,'executionInputs':235,'retainedArtifacts':12,'validatedCurrentBuildArtifacts':0,'pendingExecutionArtifactRecords':12,'syntheticRealShapedProposedFixtures':1,'syntheticRealShapedAcceptedFixtures':1,'syntheticFixtureWriterFiles':21,'syntheticFixtureCurrentArtifacts':12,'syntheticFixtureWriterReviews':4,'stages':39,'publicCalldata':37,'privateRevealHashRecords':2},
        'notEvidenceOf':['independent design review','writer implementation or parser acceptance','current build or Forge tests','HOOK-6 final integrated acceptance','fork/preflight/live simulation','signing/broadcast/receipts/finality','publication or submission']
    }
    if args.write_report:
        target=Path(args.write_report)
        if not target.is_absolute(): target=v.root/target
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(canonical(report))
    print(json.dumps({'status':report['status'],'checksTotal':len(v.results),'checksPassed':passed,'checksFailed':failed,'report':args.write_report,'failures':[x for x in v.results if not x['pass']][:20]},indent=2))
    return 0 if failed==0 else 1

if __name__=='__main__': sys.exit(main())
