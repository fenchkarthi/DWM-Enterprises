import * as React from "react"

const Popover = ({ children, ...props }: any) => <div {...props}>{children}</div>
const PopoverTrigger = ({ asChild, children, ...props }: any) => <button type="button" {...props}>{children}</button>
const PopoverContent = React.forwardRef<HTMLDivElement, any>(
    ({ className, align = "center", sideOffset = 4, ...props }, ref) => (
        <div ref={ref} className={className} {...props} />
    )
)
PopoverContent.displayName = "PopoverContent"

export { Popover, PopoverTrigger, PopoverContent }
