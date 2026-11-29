// The app's colours, shared with every page (ui/public/palette.css).
import "../../public/palette.css";
import { mount } from "svelte";
import App from "./App.svelte";

mount(App, { target: document.getElementById("app")! });
