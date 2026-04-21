SMALL_MAZE = """\
%%%%%%%%%%%%%%%%%%%%
%             %    %
% %% %% %%%%% % %% %
%  %  %       % %  %
%% % %%%% %%% % %%%%
%  %      %   %    %
% %%% %% %%%% %%%% %
%   % %  %    %    %
%%% % % %%%% %%%% %%
%   %   %         S%
% %%% %%%%% %%% %%%%
%             G    %
%%%%%%%%%%%%%%%%%%%%"""

MEDIUM_MAZE = """\
%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%            %             %
% %%%%%%%%%% % %%%%%%%%%%% %
% %          %           % %
% % %%%% %%%%%%%%%% %%%% % %
% % %              %     % %
% % % %%%% %%% %%%%%%%%% % %
% %   %    %       %   % % %
% %%%%% %% %%% %% %%   % % %
%       %      %   %   %   %
% %%%%% %%% %% %%% %%% % % %
% %         %         %  % %
%   %%% %%% % %%% %%%   % %%
% % %       %     %   % %  %
% %%% %%% %%% %%% %%% % %%%%
%     %       %         %  %
%%%%% %%% %% %%% %%%%% % % %
%     %    %   %       % % %
% %%% % %% %%% %%% %%%%% % %
%   %   %         %      % %
% %%% %%% %%% %% %%% %%%%% %
%S           %            G%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%"""

def get_pacman_layout(name='smallMaze'):
    raw   = SMALL_MAZE if name == 'smallMaze' else MEDIUM_MAZE
    lines = raw.splitlines()
    width = max(len(l) for l in lines)
    lines = [l.ljust(width) for l in lines]
    rows, cols = len(lines), width
    grid  = [[0]*cols for _ in range(rows)]
    start = (0, 0)
    goal  = (rows-1, cols-1)
    for r, line in enumerate(lines):
        for c, ch in enumerate(line):
            if   ch == '%': grid[r][c] = 1
            elif ch == 'S': start = (r, c)
            elif ch == 'G': goal  = (r, c)
    return grid, start, goal, name
