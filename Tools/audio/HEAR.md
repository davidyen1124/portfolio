# How to hear a file (for the listener, Astra)

Codex can play audio to the model only through `audio()` in an exec cell. This exact cell works. Output of one command is
cut at 1 MB, so the file is read in slices; one file per cell; play each file once.

```
// @exec: {"max_output_tokens": 400000, "yield_time_ms": 60000}
store('play',`async f=>{let data='';for(let i=0;i<14;i++){let r=await tools.exec_command({cmd:'dd if='+f+' bs=600000 skip='+i+' count=1 2>/dev/null | base64',max_output_tokens:1500000});let s=r.output.replace(/\\s/g,'');if(!s)break;data+=s}text(data.length);audio('data:audio/wav;base64,'+data)}`);await eval(load('play'))('<absolute path>.wav')
```

Later cells: `// @exec: {"max_output_tokens": 400000, "yield_time_ms": 60000}` then `await eval(load('play'))('<path>')`. If the tool says the audio was
omitted, nothing was played: fix the cell. If you still can't hear, say so and stop. Never guess marks. Use your ears, no
whisper, no spectrograms, no other tools in their place. Never print base64. Don't play anything through the Mac's speakers.
Write notes straight after each file, before the next.
