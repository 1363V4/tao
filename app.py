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
We'll start by writing an HTML page.
Wild, I know.

Stario lets you create HTML in Python.
Just import what you need.
'''

from stario.html import Html, Head, Meta, Title, Link, Script, Style, Body, H1, P, Div, A

'''
Stario has two special helpers:
- data for Datastar attributes like 'data-on:clik'
- asset to help the browser cache stuff
'''

from stario.datastar import data
from stario.http import asset

'''
Alright, read to go!
We like to do view as a function of state.
Just assume that 'state' here is a dictionary
with all the information we'll need.
'''

async def make_html_page(state):
    '''
    We do a trick where we can change the CSS of the page.
    Why not?
    We can morph the whole HTML after all :)
    '''

    reps = int(state['reps'])
    custom_css = f'''
:root {{
    --light: {reps / 100}
}}
::view-transition-group(*) {{
	animation-duration: {2 - 2 * reps / 100}s;
}}
    '''

    '''
    Nice. Now we do keyboard navigation.
    Based on state, we're gonna output different controls.
    True hypermedia baby!
    '''

    match (state.get("previous"), state.get("next")):
        case (None, None): # shouldn't happen but we cover all 4 cases
            arrow_navigation = "null"
        case (None, _): # page after
            arrow_navigation = f"evt.key == 'ArrowRight' ? window.location = '{state['next']}' : null"
        case (_, None): # page before
            arrow_navigation = f"evt.key == 'ArrowLeft' ? window.location = '{state['previous']}' : null"
        case (_, _): # page after and before
            arrow_navigation = f"evt.key == 'ArrowLeft' ? window.location = '{state['previous']}' : evt.key == 'ArrowRight' ? window.location = '{state['next']}' : null"
    if reps == 100: # once enlightened, remove controls
        arrow_navigation = "null"

    '''
    Let's go, good ol' HTML

    If you pass a string, it will be displayed: P("blue")
    If you pass a dict, that goes as attributes: Button({'disabled': True})
    If you pass another HTML element, it goes as child: P("pod", P("pea"))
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
                'src': f"/static/{asset('js/datastar.js')}" # included with stario
            }),
            Style(
                custom_css # that we prepared before
            )
        ),
        # That was the head part, very easy
        Body(
            {'class': "gc"}, # using 'gc' from our utility CSS gold.css
            data.on("keydown", arrow_navigation, window=True, throttle="1s"),
            Div(
                {'id': "container"},
                H1(state["title"]), # we get the state, we put it here
                P(state["content"]),
                Div(
                    {'id': "arrow-container"},
                    A(
                        {'href': state.get("previous")},
                        "⬅️",
                    ) if state.get("previous") else P(), # an empty P not to mess up the grid
                    A(
                        {'href': state.get("next")},
                        "➡️",
                    ) if state.get("next") else None, # None or "" will not get rendered by Stario. Practical!
                ),
                # Initially, I wanted to have real-time views.
                # Very easy to do!
                # But I wanted my example very simple so I removed it
                # Let's say it's left as an exercise to the reader ;)
                #
                # P(
                #     {'class': "view-text"},
                #     "All-time views: ",
                #     state["reps"]
                # ),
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
OK! Our page is done.
Now when do we send it?
Like in most frameworks, we'll make a function for that.

Functions in Stario have two arguments: 
- c (Context): think 'everything that comes in'
- w (Writer): think 'everything that comes out'
'''

import json

async def home(c: Context, w: Writer):
    '''
    We read our 'database'
    Here, just a json file I made by hand
    '''
    json_database_path = Path(__file__).parent / "data.json" 
    json_database = json.loads(json_database_path.read_text())

    '''
    We read the incoming cookies
    'Incoming' so we reach for 'c'
    '''
    reps = c.req.cookies.get('reps', 0)

    '''
    The tail is the URL part after the website
    like example.com/paintings and example.com/drawings
    We'll use that
    '''
    match c.req.tail:
        case "": # the home page, example.com and example.com/
            state = json_database["state"] # start with the first lesson called 'state'
        case tail if tail in json_database:
            if tail == "state": # user did a full read already, they get rewarded
                reps = min(int(reps) + 10, 100)
            state = json_database[tail] # another tail, another state
        case _:
            html_response = "404 not found (your fault, this dog can fetch)"
            w.html(html_response)
            return # incorrect tail? we just return early, thus closing the connection
    
    state['reps'] = reps # add more info to the state
    html_response = await make_html_page(state) # create the page
    w.cookie("reps", reps, httponly=True, secure=True) # add a cookie
    w.html(html_response) # and send!

'''
We're almost done!
All that's left is starting the app.
'''

async def main():
    '''
    RichTracer() will print the app messages as it runs.
    Very useful, nice colors.
    For production, use the more 'serious' JsonTracer()
    You'll handle it.
    '''
    with RichTracer() as tracer:
        app = Stario(tracer)
        app.assets("/static", Path(__file__).parent / "static") # Mount your static assets in the app
        app.get("/*", home) # Any request will be handled by our home function
        await app.serve(host="127.0.0.1", port=8000) # See it on localhost, but you can use Unix sockets

'''
And voilà!
Ready to serve.
We just have give that to asyncio main loop and let it run.
'''

def serve():
    asyncio.run(main())

'''
Now, see we wrapped it inside a serve() function.
You could just call asyncio.run(main())
But if you want auto-reload
(and we want auto-reload because we're in development yet)
we're just gonna use watchfiles, like that.
'''

from watchfiles import run_process

if __name__ == "__main__":
    run_process(
        Path(__file__).parent, 
        target=serve
    )

'''
All done.
What you can do next:
- try it yourself (highly recommended)
- mess around with the data, the HTML, the functions
- go see the CSS file
- make your own app with uvx stario init
'''
