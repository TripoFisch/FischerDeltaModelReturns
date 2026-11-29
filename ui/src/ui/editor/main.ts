// The model editor (#131). Its colours are the shared palette's.
import "../../../public/palette.css";
import { mount } from "svelte";
import Editor from "./Editor.svelte";

mount(Editor, { target: document.getElementById("app")! });
