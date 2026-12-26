"""Quality layer of the code reels, installed by code_reel_probe.py: more time for the step-by-step path, open creative
goals in the prompts, and a last picture review with its own time. A 2D reel whose frames were mostly never reviewed gets
the file review_held, and the workflow does not send it on. Reasoning effort settings are left as they are."""
import json
import os
import re
import sys
import time

import requests

STEP_TIME = 65 * 60          # step-by-step path (was 45 minutes)
OPENROUTER_TIME = 90 * 60    # both OpenRouter paths together (was 60)
REVIEW_TIME = 15 * 60        # reserved for the last review ...
REPAIR_TIME = 20 * 60        # ... and for rewriting the weakest scenes after it
JOB_TIME = 220 * 60          # both stop here at the latest, so the job (240 minutes) can still keep the package
SILENCE = 150                # seconds a reviewer may send nothing (writing allows 300)
END = [float('inf')]
NEEDED = 0.75                # share of scenes that a vision model must have seen
GOOD, REPAIRS = 7, 4         # scenes scoring below GOOD are rewritten, at most REPAIRS of them
NVIDIA = 'https://integrate.api.nvidia.com/v1/chat/completions'
OPENROUTER = 'https://openrouter.ai/api/v1/chat/completions'
MAIN = 'nvidia/nemotron-3.5-super-vl-120b-a12b'
SEEN = {}                    # picture sheet -> (score, fixes)

STORY_GOALS = ('\nAim high on every reel, in ways that suit its own topic: a fresh visual idea for each line, staging that '
               'makes the meaning clear with the sound off, the key object shown large and exactly where the line says it is '
               '(inside, behind or under something: use a cutaway or see-through view), characters that act and react, and '
               'a change of scale or viewpoint where it surprises. These are goals, not a template: any style, layout, '
               'animation or effect that tells this story better is welcome.')
DRAW_GOALS = ('\nSmooth motion: ease every movement, let beats overlap, avoid sudden jumps and keep something moving until '
              'the scene ends. Labels and effects never cover a face or each other. Anything the story needs that is not '
              'ready-made, build yourself from shapes and animate it frame by frame with t and p.')


def noting_ask(ask):
    """Remembers which pictures the step-by-step review has judged."""
    def go(what, prompt, parse, size, think=True, models=None, images=(), tries=6):
        result = ask(what, prompt, parse, size, think, models, images, tries)
        if what == 'picture review':
            for n, scene in re.findall(r'Picture (\d+) is scene (\d+)\.', prompt):
                if int(scene) - 1 in result and 0 < int(n) <= len(images):
                    SEEN[images[int(n) - 1]] = result[int(scene) - 1]
        return result
    return go


def noting_review(review):
    def go(ag, sheet, line, shot):
        verdict = review(ag, sheet, line, shot)
        if verdict:
            SEEN[sheet] = verdict
        return verdict
    return go


def reviewers():
    out = [(NVIDIA, os.environ[n], MAIN) for n in ('NVIDIA_API_KEY', 'NVIDIA_API_KEY_2', 'NVIDIA_API_KEY_3')
           if os.environ.get(n)]
    if os.environ.get('OPENROUTER_API_KEY'):
        models = os.environ.get('OPENROUTER_VISION_MODELS') or 'google/gemma-4-31b-it:free,nvidia/nemotron-3.5-super-vl:free'
        out += [(OPENROUTER, os.environ['OPENROUTER_API_KEY'], m.strip()) for m in models.split(',') if m.strip()]
    return out


def look(base, ag, sheet, line, deadline, memory):
    """(score, fixes) from the first vision model that answers. Busy models are asked again until the deadline. The last
    review starts with a clean slate: a model that was limited or dropped a connection while writing may well answer now."""
    prompt = ('Three moments (start, middle, end) of one animated scene, left to right. Narration: %s\nJudge as a strict '
              'animation director: clear without sound, objects recognisable and where the narration says they are, nothing '
              'covering a face or a label, empty space, real change over time. Reply with JSON only: {"score": 1-10, '
              '"fixes": [up to 4 concrete drawing changes]}.' % line)
    content = [{'type': 'text', 'text': prompt}, {'type': 'image_url', 'image_url': {'url': sheet}}]
    send = getattr(base, 'raw_stream', base.stream)   # not through the writing phase's memory of failures
    dead, resting, faults = memory.setdefault('dead', set()), memory.setdefault('resting', {}), memory.setdefault('faults', {})

    def fault(url, model):
        """No usable answer: every key of this model rests, so another model gets the next turn; three in a row drop it."""
        faults[(url, model)] = faults.get((url, model), 0) + 1
        for u, k, m in reviewers():
            if (u, m) == (url, model):
                resting[(k, m)] = time.time() + 60
                if faults[(url, model)] >= 3:
                    dead.add((k, m))

    while time.time() < deadline:
        alive = [p for p in reviewers() if p[1:] not in dead]
        if not alive:
            break
        ready = [p for p in alive if resting.get(p[1:], 0) <= time.time()]
        if not ready:
            time.sleep(max(1.0, min(min(resting[p[1:]] for p in alive), deadline) - time.time()))
            continue
        url, key, model = ready[0]
        silence, base.SILENCE = base.SILENCE, SILENCE
        try:
            r, text = send(url, key, {'model': model, 'temperature': 0.2, 'max_tokens': 12000,
                                      'messages': [{'role': 'user', 'content': content}]})
            code = r.status_code
            if code < 400:
                d = json.loads(base.tidy(text))
                verdict = float(d['score']), [str(f) for f in d.get('fixes') or []][:4]
                faults.pop((url, model), None)
                return verdict
            print('[quality] reviewer HTTP %s | %s' % (code, model), flush=True)
            if code == 408 or (code == 429 and not ag.DAILY.search(r.text)):
                resting[(key, model)] = time.time() + 60    # busy: ask again later, however often
            elif code < 500:
                dead.add((key, model))                      # bad key, daily quota, or this request never works here
            else:
                fault(url, model)
        except (requests.RequestException, ValueError, KeyError, TypeError) as ex:
            print('[quality] reviewer failed | %s | %s' % (model, str(ex)[:150]), flush=True)
            fault(url, model)
        finally:
            base.SILENCE = silence
    return None


def review_reel(base, ag, cr, data):
    """Reviews every scene nobody has seen, then rewrites the weakest ones. Changes data['scenes']; returns verdicts."""
    kit, scenes, lines = data['kit'], data['scenes'], data['lines']
    studio, orm = sys.modules.get('__main__'), sys.modules.get('code_reel_openrouter')
    chain = sys.modules.get('code_reel_chain')
    if chain:
        chain.USED[0] = 0   # its own request budget
    browser = cr.Browser('2d', data['style'])

    def sheet_of(code):
        return browser.page.evaluate('([k,c]) => window.__sheet(k,c)', [kit, code])

    try:
        verdicts, memory = {}, {}
        base.UNTIL[0] = deadline = min(time.time() + REVIEW_TIME, END[0])
        for i, code in enumerate(scenes):
            try:
                sheet = sheet_of(code)
                repeat = i and code == scenes[i - 1]   # a copy of its neighbour is judged against its own line
                verdict = (None if repeat else SEEN.get(sheet)) or look(base, ag, sheet, lines[i], deadline, memory)
                if verdict:
                    verdicts[i] = verdict
                    print('[quality] scene %d score %s' % (i + 1, verdict[0]), flush=True)
            except Exception as ex:  # noqa
                print('[quality] scene %d not reviewed | %s' % (i + 1, str(ex)[:200]), flush=True)

        weak = sorted((v[0], i) for i, v in verdicts.items() if v[0] < GOOD and v[1])[:REPAIRS]
        base.UNTIL[0] = deadline = min(time.time() + REPAIR_TIME, END[0])
        for score, i in weak if orm and hasattr(studio, 'ask') else []:
            try:
                check = cr.check_code(browser, kit)

                def parse(text):
                    return check({'code': orm.sections(text).get('SCENE %d' % (i + 1), '')})

                code = studio.ask(
                    'repair 1 scenes',
                    'Rewrite one scene of an animated reel so that it is clearly better.\n%s\nShared kit K (source, call it, '
                    'do not redefine it):\n%s\nNarration: %s\nA director saw the rendered frames and asks: %s\nCurrent code:\n%s\n'
                    'Return the complete new scene as plain text: the line === SCENE %d ===, the code, the line === END ===. No '
                    'code fences, no while loops, no Math.random, no comments.'
                    % (cr.API_2D + base.TOON_API, kit[:14000], lines[i], '; '.join(verdicts[i][1]), scenes[i][:6000], i + 1),
                    parse, 24000)
                again = look(base, ag, sheet_of(code), lines[i], deadline, memory)
                if again and again[0] >= score:
                    scenes[i], verdicts[i] = code, again
                    print('[quality] scene %d rewritten, score %s -> %s' % (i + 1, score, again[0]), flush=True)
            except (SystemExit, Exception) as ex:  # noqa
                print('[quality] scene %d kept | %s' % (i + 1, str(ex)[:200]), flush=True)
        return verdicts
    finally:
        base.UNTIL[0] = None
        try:
            browser.browser.close()
            browser.pw.stop()
        except Exception as ex:  # noqa
            print('[quality] browser close |', str(ex)[:100], flush=True)


def gate(base, ag, cr, out):
    page, held = os.path.join(out, 'index.html'), os.path.join(out, 'review_held')
    try:
        with open(page, encoding='utf-8') as fh:
            html = fh.read()
        start = html.index('const DATA=') + len('const DATA=')
        data, end = json.JSONDecoder().raw_decode(html, start)
        if data.get('mode') != '2d':
            return                       # there is no picture review for 3D
        before = list(data['scenes'])
        studio = sys.modules.get('__main__')
        run = studio.polished(review_reel) if hasattr(studio, 'polished') else review_reel
        verdicts = run(base, ag, cr, data)
        if data['scenes'] != before:
            new = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
            with open(page, 'w', encoding='utf-8') as fh:
                fh.write(html[:start] + new + html[end:])
        total = len(data['scenes'])
        report = {'reviewed': len(verdicts), 'total': total, 'scores': {str(i + 1): v[0] for i, v in sorted(verdicts.items())}}
        with open(os.path.join(out, 'review.json'), 'w', encoding='utf-8') as fh:
            json.dump(report, fh)
        problem = None if len(verdicts) >= NEEDED * total else 'only %d of %d scenes were reviewed' % (len(verdicts), total)
    except (SystemExit, Exception) as ex:  # noqa
        problem = 'the review could not run: %s' % str(ex)[:200]
    if problem:
        with open(held, 'w', encoding='utf-8') as fh:
            fh.write(problem + '\n')
        print('::warning::reel held back, ' + problem, flush=True)
    else:
        print('[quality] review passed | %d of %d scenes seen' % (len(verdicts), total), flush=True)


def install(base, ag, cr):
    END[0] = time.time() + JOB_TIME
    base.CRAFT += STORY_GOALS
    cr.API_2D += DRAW_GOALS
    studio = sys.modules.get('__main__')
    if hasattr(studio, 'with_backup'):
        studio.STUDIO_TIME, studio.OPENROUTER_TIME = STEP_TIME, OPENROUTER_TIME
        studio.ask = noting_ask(studio.ask)
    base.review_picture = noting_review(base.review_picture)
    main = base.main

    def main_then_review():
        main()
        gate(base, ag, cr, sys.argv[sys.argv.index('--out') + 1])

    base.main = main_then_review
