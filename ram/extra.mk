# Include after the pinned m-apps Makefile. Universal kit avoids assuming
# a board on failure. The two payloads get separate board-specific trailers.
friendlyfm_CFG := --cfg friendly_detect --cfg friendly_browser
friendlysmk_CFG := --cfg friendly_smk
$(eval $(call APP_template,friendlyfm,any))
$(eval $(call APP_template,friendlysmk,any))
build/any/friendlyfm.elf: build/bridge/fm.o build/bridge/host.o build/bridge/probe.o build/bridge/library.o
build/any/friendlysmk.elf: build/bridge/smk.o
friendlystart_CFG := --cfg friendly_start
$(eval $(call APP_template,friendlystart,any))
build/any/friendlystart.elf: build/bridge/startup.o
friendlydetect_CFG := --cfg friendly_detect
$(eval $(call APP_template,friendlydetect,any))
build/any/friendlydetect.elf: build/bridge/detect.o build/bridge/capacity.o
friendlytrial_CFG := --cfg friendly_detect
$(eval $(call APP_template,friendlytrial,any))
build/any/friendlytrial.elf: build/bridge/trial_session.o build/bridge/trial_host.o build/bridge/trial_target.o
friendlyfat_CFG := --cfg friendly_detect
$(eval $(call APP_template,friendlyfat,any))
build/any/friendlyfat.elf: build/bridge/fat_session.o build/bridge/fat_host.o build/bridge/fat_probe.o
