"""main.py: testes para impl. do ~orgparser~"""

from pathlib import Path
from string import Template

error_message = Template("[ERROR::${module}::${class_name}::${class_method}()] ${message}")

def error(module: str, class_name: str, class_method: str, message: str) -> str:
    return error_message.substitute(module=module, class_name=class_name, class_method=class_method, message=message)

from parser.lexer.scanner import SourceLine

from parser.lexer import Scanner
from parser.lexer.token import Token
from parser.lexer.lexer import Lexer
from parser.parser.parser import Parser
from sync.synchronizer import Synchronizer
from sync.repository import TaskRepository
from sync.extractor import TaskExtractor
from model.task import Task
from parser.writer import Writer
from services.OrgScanner import OrgScanner, JobType, JobStatus, Job, Worker, OrgElement


data: str = """#+TITLE: Projeto

* TODO Implementar parser :python:

:PROPERTIES:
:ID: abc
:OWNER: me
:END:

Texto.

** DONE Lexer

Mais texto."""

org_roam_path: Path = Path("/home/nrdc/org/roam/vault")

def test_planning_roundtrip():
    src = """:PROPERTIES:
:ID: 202608061700
:CDATE: <2026-08-06 Mon 17:00>
:END:
    
* TODO Tarefa
SCHEDULED: <2026-08-10 Mon>
:PROPERTIES:
:ID: abc123
:END:

Corpo da tarefa."""

    source = list(Scanner.from_text(src))
    tokens = list(Lexer.tokenize(source))
    doc    = Parser.from_tokens(tokens).parse()
    W = Writer()
    assert doc.headlines[0].planning == {"SCHEDULED": "<2026-08-10 Mon>"}
    assert "SCHEDULED: <2026-08-10 Mon>" in Writer().write(doc)
    
if __name__ == '__main__':    
    #   scan for org files
    files: list[Path] = OrgScanner.scan(org_roam_path)
    print(f"Found {len(files)} files.")
    
    
    sources:    list[list[SourceLine]] = []
    tokens:     list[list[Token]] = []
    documents:  list[OrgElement] = []
    
    with open("orgparser.log", "w") as log_file:    
        #   invoque workers para cada arquivo
        for i in range(len(files)):
            job: Job = Job(type=JobType.SOURCE, file=files[i], status=JobStatus.PENDING)
            print(f"Processing {job.file} with job type {job.type.name}...")
            
            #   source extraction from file job
            print(f"Extracting source from `{job.file}`...", end="")
            try:
                source: list[SourceLine] = Worker.source(job.file)
                sources.append(source)
                job.type = JobType.SOURCE
                job.status = JobStatus.COMPLETED
                print("Done:\n")
                
                for idx, line in enumerate(source):
                    print(f"{line.number:04d}: {line.text}")
                
            except ValueError as e:
                print(f"Error occurred while processing {job.file}: {e}")
                job.status = JobStatus.FAILED
                continue
            
            print(job, file=log_file);
            
            #   lexical analysis job
            print(f"Lexing source from `{job.file}`...", end="")
            try:
                token: list[Token] = Worker.lex(source)
                tokens.append(token)
                job.type = JobType.LEX
                job.status = JobStatus.COMPLETED
                print("Done.\n")
                
                for idx, t in enumerate(token):
                    print(f"{idx:04d}: {t.type.name} - {t.value}")
                
            except ValueError as e:
                print(f"Error occurred while processing {job.file}: {e}")
                job.status = JobStatus.FAILED
                continue
            
            print(job, file=log_file);
            
            #   syntactic analysis job
            print(f"Parsing tokens from `{job.file}`...", end="")
            try:
                parser: Parser = Parser.from_tokens(token, path=job.file)
                document: OrgElement = parser.document
                documents.append(document)
                job.type = JobType.PARSE
                job.status = JobStatus.COMPLETED
                print("Done.\n")
                
            except ValueError as e:
                print(f"Error occurred while processing {job.file}: {e}")
                job.status = JobStatus.FAILED
                continue
            
            print(job, file=log_file);
            
            #   write job
            print(f"Writing document from `{job.file}`...", end="")
            try:
                writer: Writer = Writer()
                node: str = writer.write(document)
                job.type = JobType.WRITE
                job.status = JobStatus.COMPLETED
                print("Done.")
            except ValueError as e:
                print(f"Error occurred while processing {job.file}: {e}")
                job.status = JobStatus.FAILED
                continue
            
            print(job, file=log_file);
            print(f"Document from `{job.file}`:\n{node}\n")