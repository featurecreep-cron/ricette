"""The app image: one gunicorn process, unprivileged, plain HTTP on one port, no Node runtime."""

import pytest

from tests.system.stack import docker, fetch, image_config, published_port, stack

pytestmark = pytest.mark.docker

# Lists every process but its own: this script's command line is itself multi-line, so it is
# excluded by PID rather than by matching its text.
LIST_PROCESSES = (
    "import os\n"
    "for pid in sorted((p for p in os.listdir('/proc') if p.isdigit()), key=int):\n"
    "    if int(pid) == os.getpid(): continue\n"
    "    try: cmd = open(f'/proc/{pid}/cmdline','rb').read().replace(b'\\0', b' ').decode().strip()\n"
    "    except OSError: continue\n"
    "    if cmd: print(pid, cmd)\n"
)


def test_image_runs_as_an_unprivileged_user(image: str) -> None:
    user = str(image_config(image).get("User") or "")
    uid = docker("run", "--rm", "--entrypoint", "id", image, "-u").stdout.strip()

    assert user not in ("", "root", "0", "0:0")
    assert uid != "0"


def test_image_exposes_exactly_one_port(image: str) -> None:
    ports = image_config(image).get("ExposedPorts") or {}

    assert isinstance(ports, dict) and list(ports) == ["8000/tcp"]


def test_image_contains_no_node_runtime(image: str) -> None:
    found = docker(
        "run", "--rm", "--entrypoint", "sh", image, "-c",
        "command -v node nodejs npm; find / -xdev \\( -name node -o -name nodejs \\) -type f 2>/dev/null",
        check=False,
    ).stdout.strip()

    assert found == ""


def test_running_container_is_one_gunicorn_process_serving_plain_http(image: str) -> None:
    port = published_port()
    with stack(f"http://localhost:{port}/", RICETTE_PORT=str(port)) as s:
        assert fetch(f"http://localhost:{port}/api/openapi.json").status == 200
        processes = docker("exec", s.container("app"), "python", "-c", LIST_PROCESSES).stdout.splitlines()

    pid1 = [p for p in processes if p.startswith("1 ")]
    assert pid1 and "gunicorn" in pid1[0], processes
    assert all("gunicorn" in p for p in processes), processes
