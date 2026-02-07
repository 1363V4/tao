'''
Hello there!

Let me tell you how I built the Tao of Datastar website.
https://data-star.dev/guide/the_tao_of_datastar/

You will find all the comments you need here.
Let's start with the simple imports:
- asyncio to write asynchronous code
- pathlib is very handy for files
'''

import asyncio
from pathlib import Path

'''
Ok! Let's import Stario.

Stario is a python framework developed specially for Datastar.
https://stario.dev/

You can use Datastar with ANYTHING!
FastAPI, Django, Flask, Quart, Sanic, httptools, cherrypy...
Anything!

Personally, I find Stario an absolute joy to work with.
So let's go! We import:
- Stario, the main app
- Context & Writer (which roughly correspond to Request and Response)
- Tracers to log stuff (Rich for dev, Json for prod)
'''

from stario import Stario, Context, Writer, RichTracer, JsonTracer

'''
delete that after
'''

from watchfiles import run_process

'''
We'll start by writing an HTML page.
Wild, I know.
'''

from stario.html import Html, Head, Meta, Title, Link, Script, Style, Body, H1, P, Div, A

from stario.http import asset

from stario.datastar import data


async def make_html_page(state):
    reps = int(state['reps'])
    custom_css = f'''
:root {{
    --light: {reps / 100}
}}
::view-transition-group(*) {{
	animation-duration: {2 - 2 * reps / 100}s;
}}
    '''
    return Html(
        {'lang': "en"},
        Head(
            Meta({'charset': "UTF-8"}),
            Meta(
                {"name": "viewport", "content": "width=device-width, initial-scale=1"}
            ),
            Title("The Tao"),
            Link({
                'rel': "icon",
                'href': f"/static/{asset('img/favicon.ico')}"
            }),
            Link({
                'rel': "stylesheet",
                'href': f"/static/{asset('css/site.css')}"
            }),
            Script({
                'type': "module",
                'src': f"/static/{asset('js/datastar.js')}"
            }),
            Style(
                custom_css
            )
        ),
        Body(
            {'class': "gc"},
            # {"style": {"--light": state['reps'] / 100}},
            Div(
                {'id': "container"},
                H1(state["title"]),
                P(state["content"]),
                Div(
                    {'id': "arrow-container"},
                    A(
                        {'href': state.get("previous")},
                        "⬅️",
                    ) if state.get("previous") else P(),
                    A(
                        {'href': state.get("next")},
                        "➡️",
                    ) if state.get("next") else None,
                ),
                P(
                    {'class': "view-text"},
                    "All-time views: ",
                    state["reps"]
                ),
                # P(
                #     {'class': "view-text"},
                #     data.on("offline", "console.log('ok'); el.innerHTML = 'uh'", window=True),
                #     "Currently on this page: ",
                #     state["current_views"]
                # ),
            )
        )
    )

'''
xxx
'''

import json

async def home(c: Context, w: Writer):
    json_database_path = Path(__file__).parent / "data.json" 
    json_database = json.loads(json_database_path.read_text())

    reps = c.req.cookies.get('reps', 0)

    match c.req.tail:
        case "":
            state = json_database["state"]
        case tail if tail in json_database:
            if tail == "state":
                reps = min(int(reps) + 10, 100)
            state = json_database[tail]
        case _:
            html_response = "404 not found (your fault, this dog can fetch)"
            w.html(html_response)
            return
    
    state['reps'] = reps
    html_response = await make_html_page(state)
    w.cookie("reps", reps, httponly=True, secure=True)
    w.html(html_response)

# APP

async def main():
    # with JsonTracer() as tracer:
    with RichTracer() as tracer:
        app = Stario(tracer)
        '''
        xxx
        '''
        app.assets("/static", Path(__file__).parent / "static")
        app.get("/*", home)
        await app.serve(host="127.0.0.1", port=8000)

def serve():
    asyncio.run(main())

if __name__ == "__main__":
    run_process(
        Path(__file__).parent, 
        target=serve
    )
