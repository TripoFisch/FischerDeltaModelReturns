// Help on settings: a key to every choice in the map's Display menu and time
// strip, for one region. Its colours are the shared palette's, loaded first:
// the map's symbols read them as their modules load.
import "../../../public/palette.css";
import { mount } from "svelte";
import Help from "./Help.svelte";

mount(Help, { target: document.getElementById("app")! });
