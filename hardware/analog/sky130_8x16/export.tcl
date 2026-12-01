# Tk scaling is only needed for SVG text sizing in headless xschem.
if {![llength [info commands tk]]} {
    proc tk {command args} {
        if {$command eq "scaling"} {return 1.33333333333333}
        error "Unsupported Tk call in headless export: $command"
    }
}
xschem zoom_full
xschem print svg $::env(EDF_SCHEMATIC_EXPORT)
exit
