# Modpack update - Minecraft 26.3

- Added performance mods, visual tweaks, functional improvements
- fixed some Network bugs


# 🏠 Lobby Update — Minecraft 26.3 (1.12.2026)

The lobby has been upgraded to the latest Minecraft version and several outdated systems have been replaced.

## 🎁 Better Rewards
The old rewards system has been replaced with a more flexible setup with custom messages.

**For you:** clearer reward notifications and a better foundation for future rewards.

## 💰 New Economy
The lobby economy is being moved to **CashFlow**.

**For you:** your economy can be connected more reliably across the different parts of Pigeon Core.

## 👻 Horror Minigame
The **Backrooms** map has been added to the Horror minigame.

**For you:** a new place to get lost. Good luck finding your way out.

## 🏎️ Racing Minigame
The **Cove** map has been imported and integrated into the lobby.

**For you:** you can now jump straight from the lobby into the racing experience.

## ⚔️ PvP Kits available
Choose between Bow, Sword, Crossbow or Snowball!


---


# 🛡️ Proxy & Network Improvements (30.11.2026)

## 🛡️ DDoS Protection
Additional protection has been added to the network infrastructure.

**For you:** better protection against attacks and fewer interruptions caused by unwanted traffic.

## 🌐 Improved Proxy Routing
The network routing layer has been improved with Nginx Stream integration.
And doesn't rely on Cloudflare SRV records anymore.

**For you:** connections between you and the different Pigeon Core servers should be more reliable.

## 📊 Redesigned Player List
The TAB/player list has been redesigned to show more useful information.

Servers are now grouped into:

- 🏠 Lobby
- 🎮 Minigames
- ⚔️ SMP

Additional SMP statistics are also being added.

**For you:** you can see more clearly who is online, where they're playing, and what's currently happening across the network.

---

# 🌉 PigeonBridge — Cross-Server Data Sync (29.11.2026)

A new synchronization layer is being developed to connect the **Fabric and Paper servers** through a shared SQL backend.

The goal is simple: your data should stay consistent no matter which Pigeon Core server you're playing on.

##💰 Unified Economy
Your economy can be shared between the different servers instead of having separate balances.

## 🔄 Reliable Synchronization
The system keeps server data synchronized and prevents one server from accidentally becoming out of sync with another.

## 🧱 Built for the Network
PigeonBridge is designed as a central SQL- bridge between:

 **Fabric ↔ SQL ↔ Paper ↔ Economy**

**For you:** your money and other shared data can follow you across the network instead of being tied to one specific server.


---


# 💬 Discord → In-Game Chat (22.11.2026)

Discord-style features are now coming directly into Minecraft through **FlectonePulse**.

## ❓ Q&A
Ask questions directly in chat and interact with the Q&A system without leaving Minecraft.

## 🎲 Chat Games
You can now play small games directly in chat, including:

- Tic-Tac-Toe
- Dice rolls
- More interactive chat features

**For you:** the chat is becoming more than just a place to talk — there are now things to do while you're waiting or hanging around the lobby.


---


# ⚡ Infrastructure & Backups (19.11.2026)

## 🗄️ Smarter Mod Backups
The backup system can now automatically check Modrinth for mod versions and compatibility.

**For you:** backups are better organized and can keep track of which mods belong to which Minecraft version and mod loader.

## 🤖 MineCrab v4
The Discord bot has been rebuilt with a faster and more scalable system.

- Faster database handling
- Supports large numbers of servers
- Only backs up servers that were actually active
- Each Minecraft server now has its own sub-bot
- Messages are automatically forwarded to the correct server

**For you:** less spam, more reliable server information, and better awareness of which Minecraft server you're currently playing on.


---