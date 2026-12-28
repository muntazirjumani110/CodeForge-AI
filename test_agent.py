import json
import unittest
import zipfile
import io
from types import SimpleNamespace as NS
from agent_core import check_code, run_agent, valid_name, zip_files

def response(*calls, content=""):
    return NS(choices=[NS(message=NS(content=content, tool_calls=[
        NS(id=str(i), function=NS(name=name, arguments=json.dumps(args)))
        for i,(name,args) in enumerate(calls)
    ]))])

class Client:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.chat = NS(completions=NS(create=lambda **kw: next(self.replies)))

class Tests(unittest.TestCase):
    def test_workflow_and_repair(self):
        c = Client([
            response(("write_file", {"filename":"main.py","code":"print("})),
            response(("check_python", {"filename":"main.py"})),
            response(("write_file", {"filename":"main.py","code":"print(42)"})),
            response(("check_python", {"filename":"main.py"})),
            response(content="Done"),
        ])
        r = run_agent(c, "mock", "Print 42")
        self.assertTrue(r["completed"])
        self.assertEqual(r["files"]["main.py"], "print(42)")
        self.assertTrue(any(e["status"]=="error" for e in r["events"]))
        self.assertFalse(r["execution"])
    def test_no_premature_finish(self):
        c = Client([response(content="Done")])
        r = run_agent(c, "mock", "task", max_steps=1)
        self.assertFalse(r["completed"])
    def test_paths(self):
        for name in ["../secret.py", "/tmp/a.py", "abc.txt", "x/y.py"]:
            with self.assertRaises(ValueError):
                valid_name(name)
    def test_syntax(self):
        self.assertTrue(check_code("print(42)")[0])
        self.assertFalse(check_code("def x(")[0])
    def test_zip(self):
        with zipfile.ZipFile(io.BytesIO(zip_files({"main.py":"print(42)"}))) as z:
            self.assertEqual(z.read("main.py"),b"print(42)")

if __name__ == "__main__":
    unittest.main()
